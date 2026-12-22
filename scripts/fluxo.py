"""Validação local das etapas de história, voz e vídeo. Nunca chama a rede."""
import argparse
import json
import math
import re
import unicodedata
import subprocess
import sys
import tempfile
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
MOTOR = BASE.parent / "motor-de-historias" / "scripts"
ANIM = BASE.parent / "animacao-25d-3d" / "scripts"


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def label(item, key):
    value = item.get(key)
    require(isinstance(value, str) and value.strip(), f"campo ausente ou vazio: {key}")
    return value


def number(value, key):
    require(type(value) in (float, int) and math.isfinite(value) and value >= 0,
            f"valor inválido: {key}")
    return value


def run(script, *args):
    subprocess.run([sys.executable, "-X", "utf8", str(script), *map(str, args)], check=True)


def check_story(data):
    scenes = {s["id"]: s for s in data["cenas"]}
    seen = set()
    for f in data["falas"]:
        key = label(f, "id")
        require(key not in seen, f"fala repetida: {key}")
        seen.add(key)
        require(f["cena"] in scenes, f"{key}: cena desconhecida")
        at = number(f.get("at"), f"{key}: at")
        scene = scenes[f["cena"]]
        require(scene["inicio"] <= at < scene["fim"], f"{key}: entrada fora da cena")
        role = label(f, "papel")
        label(data["elenco"][role], "perfil")
        label(f, "texto")
        label(f, "intencao")
    require(seen, "sem falas, use a rota de obra muda")
    return scenes


TAG = re.compile(r"\[([^\[\]\n]+)\]")
LOW = re.compile(
    r"\b(?:whisper\w*|sussurr\w*|murmur\w*|susurr\w*|softly|quietly|breathy|"
    r"hushed|subdued|faintly|quiet voice|weakly|soft voice|low voice|voz suave|voz fraquinha|voz baixinha|under (?:my|his|her|your|their) breath|baixinho|baixinha|"
    r"(?:weak|faint|soft|quiet|low volume|fading) (?:voice|tone)|"
    r"voz (?:muito )?(?:fraca|baixa|debil|soprada|sumida|apagada)|"
    r"volume (?:baixo|reduzido)|barely audible)\b"
)


def check_direction(item, model):
    clean = label(item, "texto")
    prompt = label(item, "prompt") if "prompt" in item else clean
    tags = TAG.findall(prompt)
    if tags:
        require(model in {"eleven_v3", "eleven_v4"}, "modelo sem suporte a tags")
    for tag in tags:
        name = unicodedata.normalize("NFKD", tag.casefold())
        name = "".join(ch for ch in name if not unicodedata.combining(ch))
        name = " ".join(re.split(r"[\s_-]+", name)).strip()
        require(name, "tag vazia")
        if LOW.search(name):
            require(isinstance(item.get("excecao_vocal"), str) and item["excecao_vocal"].strip(),
                    "sussurro ou voz fraca sem pedido explícito")
    spoken = TAG.sub(" ", prompt)
    require(not any(c in spoken for c in "[]"), "colchetes inválidos")
    require(spoken.split() == clean.split(), "prompt diverge do texto limpo")


def check_cast(data):
    base = load(BASE / "references/narrador.json")
    voices = {}
    for line in data["falas"]:
        check_direction(line, data["elenco"][line["papel"]]["model_id"])
    for role in sorted({f["papel"] for f in data["falas"]}):
        entry = data["elenco"][role]
        voice = label(entry, "voice_id")
        model = label(entry, "model_id")
        label(entry, "evidencia")
        if role == "NARRADOR":
            if (voice, model) != (base["voice_id"], base["model_id"]):
                label(entry, "excecao_autorizada")
        if voice in voices:
            require(entry.get("compartilhamento") or voices[voice].get("compartilhamento"),
                    f"{role}: voz repetida sem justificativa")
        voices[voice] = entry


def check_test(data):
    # A decisão de lançar a geração fica com o agente. Este comando nunca gasta créditos.
    request = data["teste"]
    require(request.get("autorizado") is True, "teste sem autorização")
    history = data["testes"]
    require(isinstance(history, list) and not history, "limite de um teste por produção")
    require(len(label(request, "prompt")) <= 80, "teste acima de 80 caracteres")
    for field in ("objetivo", "voice_id", "model_id"):
        label(request, field)
    if "texto" in request or any(c in request["prompt"] for c in "[]"):
        check_direction(request, request["model_id"])
    estimate = request["estimate"]
    total = number(estimate["credits"], "credits")
    count = estimate["generations_count"]
    require(type(count) is int and count > 0, "quantidade de variações inválida")
    cap = min(160, number(request.get("saldo_autorizado", 160), "saldo_autorizado"))
    require(total <= cap, f"estimativa excede o limite de {cap} créditos")
    require(not estimate.get("needs_confirmation") or request.get("confirmado") is True,
            "confirmação do conector pendente")
    print(f"Teste: {count} variações, estimativa total de {total} créditos")


def duration(path):
    # Mesmo decodificador, formato e frequência de voice.py, inclusive em MP3 com padding.
    proc = subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-i", str(path),
                           "-ar", "48000", "-ac", "1", "-f", "s16le", "-"],
                          check=True, stdout=subprocess.PIPE)
    return len(proc.stdout) / 96000


def prepare(data, folder, scenes, config):
    fps = number(config["fps"], "fps")
    frames = config["frames"]
    require(fps > 0 and type(frames) is int and frames > 0, "fps ou frames inválidos")
    require(abs(frames - data["alvo"] * fps) <= 0.500001, "duração difere do roteiro")
    covered = set()
    for s in config["shots"]:
        scene = scenes[s["cena"]]
        require(round(scene["inicio"] * fps) < s["first"] <= s["last"] <= round(scene["fim"] * fps),
                f'{s["id"]}: plano fora da cena')
        covered.add(s["cena"])
    require(covered == set(scenes), "cena sem plano")
    clips, times, lengths, ranges, missing = [], {}, {}, {}, []
    for f in data["falas"]:
        key, role, take = f["id"], f["papel"], f["tomada"]
        cast = data["elenco"][role]
        require(take.get("aprovada") is True, f"{key}: falta aprovar a tomada")
        for field in ("voice_id", "model_id", "texto", "intencao"):
            require(take[field] == (f if field in ("texto", "intencao") else cast)[field],
                    f"{key}: tomada desatualizada em {field}")
        require(take.get("prompt", take["texto"]) == f.get("prompt", f["texto"]),
                f"{key}: tomada desatualizada em prompt")
        source = (folder / label(take, "file")).resolve()
        require(source.is_file() and source.is_relative_to(folder), f"{key}: arquivo local inválido")
        require(source != folder / "dialogo.wav", f"{key}: reserve dialogo.wav para a mixagem")
        if source not in lengths:
            lengths[source] = duration(source)
        at = number(f["at"], "at")
        start = number(take.get("in", 0), "in")
        end = number(take.get("out", lengths[source]), "out")
        require(start < end <= lengths[source] + 0.00001, f"{key}: corte fora do áudio")
        end = min(end, lengths[source])
        stop = at + (end - start)
        scene = scenes[f["cena"]]
        require(scene["inicio"] <= at < scene["fim"] and stop <= frames / fps + 1e-7,
                f"{key}: fala fora da montagem")
        require(stop <= scene["fim"] + 1e-7 or f.get("atravessa_corte") is True,
                f"{key}: fala atravessa corte sem indicação")
        clip = dict(id=key, file=source.relative_to(folder).as_posix(), at=at,
                    take=label(take, "id"), papel=role, voice_id=cast["voice_id"],
                    model_id=cast["model_id"], words=take.get("words", []))
        clip.update({"in": start, "out": end})
        actor = f.get("actor")
        require(role != "NARRADOR" or not actor, f"{key}: narrador fora de quadro com boca")
        if actor:
            require(actor == cast.get("actor", role), f"{key}: ator incompatível")
            clip["actor"] = actor
        elif role != "NARRADOR":
            require(f.get("fora_de_quadro") is True, f"{key}: falta actor ou fora_de_quadro")
        for a, b in ranges.setdefault(actor or role, []):
            require(at >= b - 1e-7 or stop <= a + 1e-7, f"{key}: sobreposição do mesmo falante")
        ranges[actor or role].append((at, stop))
        if not clip["words"]:
            missing.append(key)
        if clip["words"]:
            words = " ".join(label(w, "text") for w in clip["words"])
            require(not any(c in words for c in "[]"), f"{key}: tag em legenda")
        previous = start
        for i, w in enumerate(clip["words"]):
            left, right = number(w["start"], "start"), number(w["end"], "end")
            require(previous <= left < right <= end + 1e-7, f"{key}: intervalo de palavra inválido")
            previous = right
            times[f"{key}.{i}"] = dict(text=label(w, "text"), start=round(at + left - start, 9),
                                       end=round(at + right - start, 9))
        clips.append(clip)
    if missing:
        require(not data.get("exige_palavras"), "sem tempos por palavra: " + ", ".join(missing))
        print("AVISO: sem legenda automática ou articulação por palavra para", ", ".join(missing))
    cues = dict(fps=fps, frames=frames, clips=clips, controls=data.get("controls", {}))
    require(set(cues["controls"]) <= {c["actor"] for c in clips if "actor" in c},
            "controle de boca sem ator correspondente")
    config["words"] = times
    return cues


def write(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def validate(file, stage):
    file = file.resolve()
    folder = file.parent
    data = load(file)
    if stage == "fala":
        check_direction(data, label(data, "model_id"))
        return
    if stage == "teste":
        check_test(data)
        return
    run(MOTOR / "tempo.py", file)
    scenes = check_story(data)
    if stage == "historia":
        return
    check_cast(data)
    if stage == "elenco":
        return
    require(file.name == "producao.json", "use producao.json para proteger os arquivos fonte")
    config = load(folder / "project.json")
    cues = prepare(data, folder, scenes, config)
    # Publica só depois dos dois verificadores. Mantém intactas as fontes do projeto.
    with tempfile.TemporaryDirectory(dir=folder) as temp:
        temp = Path(temp)
        write(temp / "project.voz.json", config)
        run(ANIM / "project.py", "check", temp / "project.voz.json", "--out", temp / "timetable.voz.json")
        write(temp / "cues.json", cues)
        for clip in cues["clips"]:
            clip["file"] = str(folder / clip["file"])
        write(temp / "input.json", cues)
        run(ANIM / "voice.py", temp / "input.json", temp / "dialogo")
        for name in ("project.voz.json", "timetable.voz.json", "cues.json", "dialogo.wav",
                     "dialogo.json", "dialogo.srt"):
            (temp / name).replace(folder / name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("etapa", choices=["fala", "historia", "elenco", "teste", "video"])
    parser.add_argument("arquivo", type=Path)
    args = parser.parse_args()
    try:
        validate(args.arquivo, args.etapa)
    except (KeyError, OSError, TypeError, ValueError, AttributeError, subprocess.CalledProcessError) as exc:
        sys.exit(f"Falha em {args.etapa}: {exc}. Corrija a origem antes de usar saídas anteriores.")
    print("OK", args.etapa)
