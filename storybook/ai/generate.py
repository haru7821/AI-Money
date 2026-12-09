"""Gemini 이미지 API로 맞춤 동화책 일러스트 생성.

사용: python3 storybook/ai/generate.py storybook/orders/sample.json [--model MODEL] [--pages 0,1,2]
- API 키는 환경의 Network secret(x-goog-api-key)으로 프록시가 주입합니다. 코드에 키를 넣지 않습니다.
- 1) 캐릭터 기준 이미지 생성 → 2) 기준 이미지를 참조로 각 페이지 생성 (같은 얼굴 유지)
- 그림에는 글자를 넣지 않습니다. 한국어 문장은 book.html이 위에 얹습니다.
"""
import base64, json, os, sys, urllib.request, pathlib, argparse

API = "https://generativelanguage.googleapis.com/v1beta"
STYLE = ("Warm, high-quality children's picture book illustration, soft painterly digital painting, "
         "gentle cinematic lighting, rich but cozy colors, expressive cute characters with large eyes, "
         "detailed backgrounds, original style. Absolutely no text, letters or words anywhere in the image. "
         "No logos, no trademarked or famous characters.")

HAIR = {"short": "short neat hair", "long": "long straight hair", "pigtails": "two pigtails with small red ribbons", "curly": "fluffy curly hair"}
HAIRC = {"#2a1d16": "black", "#5a3a22": "dark brown", "#9a6a3a": "light brown"}
SKIN = {"#f8dcc2": "very fair", "#f0c8a0": "fair", "#e0aa80": "light tan", "#b98058": "tan brown", "#8a5a3a": "deep brown"}
OUT = {"#4a90d9": "blue", "#e86a92": "pink", "#3fa36b": "green", "#f2b631": "yellow", "#8e6bd6": "purple"}

def kid_desc(o):
    L = o["look"]
    d = (f"a {o['age']}-year-old Korean child with {HAIRC.get(L['hairColor'],'black')} {HAIR.get(L['hair'],'short hair')}, "
         f"{SKIN.get(L['skin'],'fair')} skin, wearing cozy {OUT.get(L['outfit'],'blue')} pajamas")
    if L.get("glasses"): d += ", wearing round glasses"
    if L.get("freckles"): d += ", light freckles on the cheeks"
    return d

# 페이지 장면 (book.html 페이지 순서와 동일). 하단 30%는 글을 얹을 수 있게 비교적 단순하게.
def scenes(o):
    gift = o["gift"]
    return [
      "Book cover art: the child waving happily in a snowy field at night, a huge glowing full moon behind, Santa's sleigh with reindeer flying across the moon. Leave empty sky at the top for a title.",
      None,  # 헌정 페이지는 그림 대신 장식 디자인 유지
      "Cozy bedroom on Christmas Eve at night, the child standing by a big window watching snow fall, hands clasped making a wish, a small teddy bear on a shelf, warm lamp light.",
      "Same bedroom, a friendly reindeer with a glowing red nose peeking through the frosty window, the child surprised and delighted.",
      "Santa's sleigh flying high among the stars over a small snowy Korean town with warm window lights, the child riding next to Santa, cheering, a sparkling stardust trail behind the sleigh.",
      "Inside a magical North Pole toy workshop, a big gift-making machine has broken down with puffs of steam, worried little elves, the child looking surprised.",
      "Warm workshop living room with a fireplace and Christmas tree, Santa kindly talking to the child face to face.",
      "The child pressing a big glowing button on the repaired machine, presents popping out, elves cheering, magical sparkles.",
      "Santa pinning a shiny golden star badge on the child's pajamas, elves clapping, snowy night with sparkles.",
      "Santa's sleigh flying over a cozy snow-covered house at night, quiet and peaceful, moonlight.",
      f"Christmas morning, sunlight, the child joyfully holding a wrapped present next to a decorated Christmas tree, gifts under the tree including {gift}, a small letter on the floor, golden star badge on the pajamas.",
      None,  # 산타 편지 페이지는 디자인 유지
      "Peaceful snowy night landscape with pine trees and stars, ending scene, no characters.",
    ]

def call(model, parts):
    body = {"contents": [{"parts": parts}], "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": "1:1"}}}
    req = urllib.request.Request(f"{API}/models/{model}:generateContent", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", "x-goog-api-key": os.environ.get("GEMINI_API_KEY", "injected-by-proxy")})
    with urllib.request.urlopen(req, timeout=300) as r:
        res = json.load(r)
    for part in res["candidates"][0]["content"]["parts"]:
        if "inlineData" in part: return base64.b64decode(part["inlineData"]["data"])
    raise RuntimeError("이미지가 응답에 없습니다: " + json.dumps(res)[:500])

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("order"); ap.add_argument("--model", default=os.environ.get("IMAGE_MODEL", "gemini-2.5-flash-image"))
    ap.add_argument("--pages", default="")
    a = ap.parse_args(); o = json.load(open(a.order))
    out = pathlib.Path(a.order).with_suffix("").parent.parent / "out" / ("ai_" + pathlib.Path(a.order).stem); out.mkdir(parents=True, exist_ok=True)
    ref = out / "character.png"
    if not ref.exists():
        ref.write_bytes(call(a.model, [{"text": f"{STYLE} Character reference sheet: full body front view of {kid_desc(o)}, plain light background."}]))
        print("character ->", ref)
    ref_part = {"inlineData": {"mimeType": "image/png", "data": base64.b64encode(ref.read_bytes()).decode()}}
    want = {int(x) for x in a.pages.split(",") if x} or None
    for i, sc in enumerate(scenes(o)):
        if sc is None or (want and i not in want): continue
        p = out / f"p{i:02d}.png"
        if p.exists(): continue
        p.write_bytes(call(a.model, [ref_part, {"text": f"{STYLE} Use the child in the reference image as the main character, keeping the exact same face, hair and outfit. Scene: {sc}"}]))
        print("page", i, "->", p)

if __name__ == "__main__": main()
