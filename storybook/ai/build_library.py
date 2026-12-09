"""단한권 그림 세트(라이브러리) 미리 생성.

모습 24종 = 헤어 4 × 피부톤 3 × 안경 2.  장면: 아이가 나오는 9장면 × 24 + 공용 2장면.
사용:
  python3 storybook/ai/build_library.py --model MODEL --looks short-light-0 --scenes cover,wish   # 시험
  python3 storybook/ai/build_library.py --model MODEL                                           # 전체(이어하기 지원)
결과: storybook/art/<look>/<scene>.jpg  (1024px JPEG, Pages에 그대로 배포)
키는 환경의 Network secret(x-goog-api-key)으로 주입. 코드에 키 없음.
"""
import argparse, os, base64, io, json, pathlib, sys, time, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
from PIL import Image

API = "https://generativelanguage.googleapis.com/v1beta"
ROOT = pathlib.Path(__file__).resolve().parent.parent / "art"
STYLE = ("Premium children's picture book illustration in a warm, polished 3D-animated-film-inspired painterly style: "
         "soft global illumination, gentle rim light, rich cozy colors, expressive cute characters with big shiny eyes, "
         "detailed magical backgrounds, consistent original art style. Square composition. "
         "Absolutely no text, letters, numbers, signs or words anywhere. No logos, no famous or trademarked characters.")
HAIR = {"short": "short neat black hair", "long": "long straight black hair past the shoulders",
        "pigtails": "black hair in two pigtails tied with small red ribbons", "curly": "fluffy curly black hair"}
SKIN = {"light": "light skin", "medium": "warm medium-tan skin", "deep": "deep brown skin"}
OUTFIT = "cozy red-and-cream Christmas pajamas with a small star pattern and soft slippers"
SANTA = "a kind, chubby Santa with a fluffy white beard, red suit with white fur trim, rosy cheeks"
LOOKS = [f"{h}-{s}-{g}" for h in HAIR for s in SKIN for g in "01"]

# 장면: (id, 아이 등장 여부, 설명). 아래쪽 1/3은 글을 얹을 수 있게 차분하게.
SCENES = [
 ("cover", 1, "The child waving happily in a snowy field at night, a huge glowing full moon behind, Santa's sleigh pulled by reindeer silhouetted across the moon. Keep the top third as calm empty night sky for a title."),
 ("wish", 1, "A cozy bedroom on Christmas Eve, the child standing by a large frosty window watching snow fall outside, hands clasped making a wish, a teddy bear on a shelf, warm lamp light. Keep the bottom third calm (wooden floor)."),
 ("knock", 1, "The same cozy bedroom at night, a friendly reindeer with a glowing red nose peeking in through the frosty window, the child turning around surprised and delighted. Keep the bottom third calm."),
 ("flight", 1, "Santa's sleigh flying among the stars high above a tiny snowy town with warm window lights, the child riding beside " + SANTA + ", arms raised in joy, a sparkling golden stardust trail curving into the upper-left sky. Keep the upper-left area as open sky."),
 ("broken", 1, "Inside a magical North Pole toy workshop, a big brass gift-making machine has broken down puffing steam, three worried little elves in green, the child looking surprised. Keep the bottom third calm."),
 ("talk", 1, "A warm workshop lounge with a crackling fireplace and a decorated Christmas tree, " + SANTA + " bending down and kindly talking to the child face to face. Keep the bottom third calm."),
 ("fix", 1, "The child pressing a big glowing red button on the repaired gift machine, wrapped presents popping out with sparkles, little elves cheering. Keep the bottom third calm."),
 ("badge", 1, SANTA + " pinning a shiny golden star medal on the child's pajamas, elves clapping, snowy night with magical sparkles. Keep the top quarter as calm sky."),
 ("home", 0, "Santa's sleigh with reindeer flying past the moon over a cozy snow-covered house at night, peaceful, warm light in one window. Keep the top quarter as calm sky."),
 ("morning", 1, "Bright Christmas morning in a cozy living room, the child joyfully hugging a wrapped present beside a decorated Christmas tree with gifts underneath, a small letter on the floor, a golden star medal on the pajamas. Keep the bottom third calm."),
 ("end", 0, "A peaceful snowy night landscape with pine trees, a starry sky and gentle snowfall, no characters. Keep the center calm."),
]

def call(model, parts, tries=4):
    body = {"contents": [{"parts": parts}], "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": "1:1"}}}
    for t in range(tries):
        try:
            req = urllib.request.Request(f"{API}/models/{model}:generateContent", data=json.dumps(body).encode(),
                    headers={"Content-Type": "application/json", "x-goog-api-key": os.environ.get("GEMINI_API_KEY", "injected-by-proxy")})
            with urllib.request.urlopen(req, timeout=300) as r: res = json.load(r)
            for p in res["candidates"][0]["content"]["parts"]:
                if "inlineData" in p: return base64.b64decode(p["inlineData"]["data"])
            raise RuntimeError("no image: " + json.dumps(res)[:300])
        except (urllib.error.HTTPError, RuntimeError, KeyError) as e:
            msg = e.read().decode()[:300] if isinstance(e, urllib.error.HTTPError) else str(e)
            print(f"  retry {t+1}: {msg}", file=sys.stderr); time.sleep(5 * (t + 1))
    raise RuntimeError("failed after retries")

def save_jpg(data, path):
    im = Image.open(io.BytesIO(data)).convert("RGB"); im = im.resize((1024, 1024), Image.LANCZOS)
    path.parent.mkdir(parents=True, exist_ok=True); im.save(path, "JPEG", quality=86, optimize=True)

def part(path):
    return {"inlineData": {"mimeType": "image/jpeg", "data": base64.b64encode(path.read_bytes()).decode()}}

def kid(look):
    h, s, g = look.split("-")
    d = f"a cute 6-year-old Korean child with {HAIR[h]}, {SKIN[s]}, wearing {OUTFIT}"
    return d + (", wearing round red-framed glasses" if g == "1" else "")

def do_look(model, look, scenes, style_ref):
    sheet = ROOT / look / "character.jpg"
    if not sheet.exists():
        parts = ([part(style_ref)] if style_ref else []) + [{"text": f"{STYLE} Character reference: full-body front view of {kid(look)}, standing, smiling, plain soft cream background."
                 + (" Match the art style of the reference image." if style_ref else "")}]
        save_jpg(call(model, parts), sheet); print("sheet", look)
    for sid, has_kid, desc in SCENES:
        if scenes and sid not in scenes: continue
        out = (ROOT / look / f"{sid}.jpg") if has_kid else (ROOT / "shared" / f"{sid}.jpg")
        if out.exists(): continue
        refs = [part(sheet)] if has_kid else []
        if style_ref: refs.append(part(style_ref))
        txt = f"{STYLE} " + (f"The main character is the child in the first reference image ({kid(look)}); keep exactly the same face, hairstyle, skin tone, glasses and pajamas. " if has_kid else "") + f"Scene: {desc}"
        save_jpg(call(model, refs + [{"text": txt}]), out); print(look if has_kid else "shared", sid)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--model", required=True); ap.add_argument("--looks", default="")
    ap.add_argument("--scenes", default=""); ap.add_argument("--style-ref", default=""); ap.add_argument("--workers", type=int, default=2)
    a = ap.parse_args()
    looks = [l for l in a.looks.split(",") if l] or LOOKS; scenes = {s for s in a.scenes.split(",") if s}
    sref = pathlib.Path(a.style_ref) if a.style_ref else None
    with ThreadPoolExecutor(a.workers) as ex:
        for f in [ex.submit(do_look, a.model, l, scenes, sref) for l in looks]: f.result()

if __name__ == "__main__": main()
