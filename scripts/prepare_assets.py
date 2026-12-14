"""Prepare web derivatives without changing the manuscript or source recordings."""
from pathlib import Path
import argparse
import json
import subprocess
import pymupdf
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument('--paper-root', type=Path, default=ROOT.parent / 'CVPR2027_XWorld')
args = parser.parse_args()
paper = args.paper_root
assets = ROOT / 'docs' / 'assets'
for directory in ('images', 'videos', 'posters', 'papers'):
    (assets / directory).mkdir(parents=True, exist_ok=True)

figures = {
    'teaser': 'images/teaser.pdf',
    'overview': 'ppt/pipeline.pdf',
    'multi-view-blocks': 'images/multi-view-blocks-unified.pdf',
    'robot-platform': 'images/real-world-setup.pdf',
    'robot-platform-shared-frame': 'images/real-world-setup-shared-frame.pdf',
    'robot-platform-g1': 'images/real-world-setup-unitree-g1.pdf',
    'real-world-results': 'images/real-world-success.pdf',
    'view-and-prefix-analysis': 'images/action-prefix-and-views.pdf',
    'video-predictions': 'ppt/video-generation.pdf',
    'real-world-predictions': 'ppt/video-generation-real-world.pdf',
}
audit = {'figures': [], 'videos': []}
for name, relative in figures.items():
    source = paper / relative
    width = 2200
    if name.startswith('robot-platform'):
        width = 960
    elif name.endswith('predictions'):
        width = 1600
    with pymupdf.open(source) as doc:
        page = doc[0]
        clip = page.rect
        if name == 'view-and-prefix-analysis':
            clip = pymupdf.Rect(clip.x0, clip.y0 + 14, clip.x1, clip.y1 - 23)
        scale = width / clip.width
        pix = page.get_pixmap(matrix=pymupdf.Matrix(scale, scale), clip=clip, alpha=False)
    output = assets / 'images' / f'{name}.webp'
    Image.frombytes('RGB', [pix.width, pix.height], pix.samples).save(output, 'WEBP', lossless=True, method=6)
    audit['figures'].append({'file': output.relative_to(ROOT).as_posix(), 'source': relative, 'width': pix.width, 'height': pix.height, 'bytes': output.stat().st_size})

tasks = [
    ('stack-bowl-and-block', 'side-mounted-ur5e/01_stack_bowl_and_block.mp4'),
    ('bottle-to-trash', 'side-mounted-ur5e/02_put_bottle_into_trash_can.mp4'),
    ('pour-teapot', 'side-mounted-ur5e/03_pour_water_from_teapot.mp4'),
    ('bowl-to-tray', 'side-mounted-ur5e/04_move_bowl_into_tray.mp4'),
    ('stack-blocks', 'side-mounted-ur5e/05_stack_two_blocks.mp4'),
    ('clear-table', 'side-mounted-ur5e/06_clear_the_table.mp4'),
    ('bit-insertion', 'shared-frame-ur5e/01_bit_insertion.mp4'),
    ('towel-folding', 'shared-frame-ur5e/02_towel_folding.mp4'),
    ('towel-hanging', 'shared-frame-ur5e/03_towel_hanging.mp4'),
    ('chain-packing', 'shared-frame-ur5e/04_chain_packing.mp4'),
    ('load-towel-into-washer', 'unitree-g1/01_load_towel_into_washer.mp4'),
    ('put-towels-in-basket', 'unitree-g1/02_put_towels_in_basket.mp4'),
    ('retrieve-water-bottle', 'unitree-g1/03_retrieve_water_bottle.mp4'),
    ('place-pillow-on-bed', 'unitree-g1/04_place_pillow_on_bed.mp4'),
]
for slug, original in tasks:
    source = paper / 'supplementary-materials' / original
    target = assets / 'videos' / f'{slug}.mp4'
    width = int(subprocess.check_output([
        'ffprobe', '-v', 'error', '-select_streams', 'v:0',
        '-show_entries', 'stream=width', '-of', 'csv=p=0', str(source),
    ]))
    peak_kbps = 900 if width > 960 else 620
    pending = target.with_suffix('.pending.mp4')
    try:
        subprocess.run([
            'ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', str(source),
            '-map', '0:v:0', '-vf', f'scale={min(width, 1280)}:-2:flags=lanczos',
            '-c:v', 'libx264', '-preset', 'slow', '-crf', '24',
            '-maxrate', f'{peak_kbps}k', '-bufsize', f'{2 * peak_kbps}k',
            '-pix_fmt', 'yuv420p', '-fps_mode', 'passthrough',
            '-an', '-movflags', '+faststart', str(pending),
        ], check=True)
        pending.replace(target)
    finally:
        pending.unlink(missing_ok=True)
    subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-ss', '2', '-i', str(source), '-frames:v', '1', '-vf', 'scale=min(1280\\,iw):-2', '-quality', '88', str(assets / 'posters' / f'{slug}.webp')], check=True)
    info = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration:stream=width,height,codec_name', '-of', 'json', str(target)]))
    audit['videos'].append({'file': target.relative_to(ROOT).as_posix(), 'source': original, 'metadata': info, 'bytes': target.stat().st_size})
(ROOT / '_local').mkdir(exist_ok=True)
(ROOT / '_local' / 'media-audit.json').write_text(json.dumps(audit, indent=2), encoding='utf-8')
print(json.dumps({'figures': len(audit['figures']), 'videos': len(audit['videos']), 'total_asset_bytes': sum(p.stat().st_size for p in assets.rglob('*') if p.is_file())}))
