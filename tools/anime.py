"""Sharp free-licence photo -> anime drawing of the same person (FLUX.2 klein 4B, Apache 2.0, on the CPU). Resumable.
usage: anime.py <model dir> jobs.json <out dir>
jobs.json: [{"id": "run", "img": ["photo.jpg"], "crop": [x0, y0, x1, y1] (optional, 0-1), "size": [w, h], "seed": 1, "prompt": "..."}]
"plain": 0 leaves the no-logos line out (landscapes). Without "img" it draws from the prompt alone. "STYLE" in a prompt becomes the house style. Every kit is drawn plain: no crests, sponsors or maker's logos."""
import sys, os, json, gc, time, torch
from PIL import Image, ImageOps
STYLE = ("High-end modern sports anime key visual, crisp clean black ink outlines with varied line weight, detailed cel shading with two shadow tones and bright rim light, "
         "sharp detailed eyes and hair, rich saturated colours, film quality")
PLAIN = "The clothing is completely plain fabric: no badge, no crest, no logo, no brand mark, no sponsor, no sleeve patch."
def load(j):
    out = []
    for f in j.get('img', []):
        a = ImageOps.exif_transpose(Image.open(f)).convert('RGB'); c = j.get('crop')
        if c: a = a.crop([int(v * a.size[i % 2]) for i, v in enumerate(c)])
        k = (j.get('ref', 768) ** 2 / (a.width * a.height)) ** .5  # shortcut: small reference keeps CPU time down, raise "ref" if a face drifts
        out.append(a.resize((round(a.width * k / 16) * 16, round(a.height * k / 16) * 16), Image.LANCZOS))
    return out
if __name__ == '__main__':
    from diffusers import Flux2KleinPipeline
    M, J, O = sys.argv[1], json.load(open(sys.argv[2])), sys.argv[3]; os.makedirs(O, exist_ok=True)
    J = [j for j in J if not os.path.exists(f"{O}/{j['id']}.png")]; torch.set_num_threads(int(os.environ.get('TH', '4')))
    if not J: sys.exit()
    p = Flux2KleinPipeline.from_pretrained(M, transformer=None, vae=None, torch_dtype=torch.bfloat16); E = {}
    with torch.inference_mode():
        for j in J: E[j['id']] = p.encode_prompt(prompt=j['prompt'].replace('STYLE', STYLE) + (' ' + PLAIN if j.get('plain', 1) else ''))[0]
        del p; gc.collect(); print('prompts done', flush=True)
        p = Flux2KleinPipeline.from_pretrained(M, text_encoder=None, torch_dtype=torch.bfloat16)  # one big part in memory at a time
        for j in J:
            t = time.time(); im = load(j); w, h = j['size']
            a = p(image=im or None, prompt_embeds=E[j['id']], width=w, height=h, num_inference_steps=j.get('steps', 4), generator=torch.Generator().manual_seed(j.get('seed', 1))).images[0]
            a.save(f"{O}/{j['id']}.png"); print(j['id'], round(time.time() - t), 's', flush=True)
