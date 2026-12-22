"""Restaurant adapter using shared characters and bilingual speech runtime."""
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys
import wave
import xml.etree.ElementTree as ET

from boarding_motion import elbow
from restaurant_motion import action_times, restaurant_state, map_speakers
from character_motion import animate_characters
from scene_config import ROOT, load_scene
from speech_runtime import build_viseme_timing
from verify_character_assets import compose, NS


def add(parent, tag, **attrs):
    return ET.SubElement(parent, NS+tag, {k.replace('_', '-'): str(v) for k, v in attrs.items()})


def build_scene(cfg):
    assets = {r: ET.parse(ROOT / f'assets/characters/{cfg["character_version"]}/{r}.svg').getroot()
              for r in ('traveler', 'staff')}
    root = compose(ET.parse(ROOT / cfg['background']).getroot(), assets)
    nodes = {n.get('id'): n for n in root.iter() if n.get('id')}
    arm = nodes['traveler-arm']
    for child in list(arm):
        arm.remove(child)  # Replace only runtime arm; no static passport in boarding.
    sleeve = add(arm, 'path', fill='none', stroke='url(#coat)', stroke_width=38,
                 stroke_linecap='round', stroke_linejoin='round')
    palm = add(arm, 'circle', r=17, fill='url(#skin)')
    staff_arm = add(nodes['staff'], 'path', fill='none', stroke='url(#uniform)',
                    stroke_width=30, stroke_linecap='round', stroke_linejoin='round')
    staff_palm = add(nodes['staff'], 'circle', r=14, fill='url(#skin)')
    menu = add(root, 'g', id='restaurant-menu')
    add(menu, 'rect', width=103, height=120, rx=5, fill='#8b4e45', stroke='#e3bc83', stroke_width=3)
    add(menu, 'rect', x=8, y=8, width=87, height=104, rx=3, fill='#fff0d5')
    label = add(menu, 'text', x=51, y=29, text_anchor='middle', font_size=17, fill='#684138', font_family='DejaVu Sans')
    label.text = 'MENU'
    add(menu, 'path', d='M18 45H85M18 62H75M18 79H85M18 96H60', stroke='#a98869', stroke_width=3)
    glass = add(root, 'g', id='restaurant-water')
    add(glass, 'path', d='M0 0H62L54 70H8Z', fill='#d8eeee', fill_opacity=.85, stroke='#729ba7', stroke_width=2)
    add(glass, 'path', d='M5 23H57L52 65H10Z', fill='#8bc5d8', opacity=.7)
    add(glass, 'ellipse', cx=31, cy=1, rx=31, ry=5, fill='#e9f7f6', stroke='#729ba7', stroke_width=2)
    menu_grip = add(root, 'circle', r=11, fill='url(#skin)')
    water_grip = add(root, 'circle', r=10, fill='url(#skin)')
    return root, nodes, sleeve, palm, staff_arm, staff_palm, menu, glass, menu_grip, water_grip


def apply_action(state, offsets, sleeve, palm, staff_arm, staff_palm, menu, glass, menu_grip, water_grip):
    errors = []
    for role, arm, hand, shoulder, target, origin, lengths, side in (
        ('traveler', sleeve, palm, (103, 211), state['guest_palm'], (520,320), (135,120), 1),
        ('staff', staff_arm, staff_palm, (-95,245), state['server_palm'], (1250,320), (95,85), -1),
    ):
        shoulder = (shoulder[0], shoulder[1]+offsets[role])
        point = (target[0]-origin[0], target[1]-origin[1])
        joint = elbow(shoulder, point, *lengths, side)
        arm.set('d', f'M{shoulder[0]} {shoulder[1]}L{joint[0]} {joint[1]}L{point[0]} {point[1]}')
        hand.set('cx', str(point[0])); hand.set('cy', str(point[1]))
        errors.extend(abs(math.dist(a,b)-length) for a,b,length in
                      ((shoulder,joint,lengths[0]),(joint,point,lengths[1])))
    for prop, key in ((menu,'menu'),(glass,'glass')):
        x,y = state[key]
        prop.set('transform', f'translate({x} {y})')
    for grip,key in ((menu_grip,'guest_palm'),(water_grip,'server_palm')):
        grip.set('cx', str(state[key][0])); grip.set('cy', str(state[key][1]))
    water_grip.set('visibility', 'visible' if state['glass_owner']=='staff' else 'hidden')
    return max(errors)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--scene', choices=['restaurant-ordering'], default='restaurant-ordering')
    parser.add_argument('--scene-version', default='v1')
    parser.add_argument('--locale', default='zh-CN')
    args = parser.parse_args()
    cfg = load_scene(args.scene, args.scene_version)
    out = ROOT / cfg['output']
    # A fresh frame directory prevents stale frames from earlier renders entering MP4.
    out.mkdir(exist_ok=True)
    frames = out/'frames'; frames.mkdir(exist_ok=True)
    for old in frames.glob('frame-*.png'):
        old.unlink()
    review = out/'review'; review.mkdir(exist_ok=True)
    for old in review.glob('frame-*.png'):
        old.unlink()
    def run(script, *argv):
        subprocess.run([sys.executable, str(ROOT/'scripts'/script), *map(str, argv)], cwd=ROOT, check=True)
    lesson_path = ROOT/cfg['lesson']
    run('render_lesson_audio.py', '--lesson', lesson_path, '--locale', args.locale, '--out', out/'audio')
    run('build_speaker_cues.py', lesson_path, out/'audio/subtitles.srt', out/'speaker-cues.json')
    run('build_expressive_cues.py', '--cues', out/'speaker-cues.json', '--out', out/'expressive.json')
    run('build_mouth_envelope.py', '--audio', out/'audio/dialogue.wav', '--cues', out/'speaker-cues.json',
        '--out', out/'mouth.json', '--frame-ms', 20)
    cues = json.loads((out/'speaker-cues.json').read_text())
    times = action_times(cues)
    cues = map_speakers(cues)
    expressive = json.loads((out/'expressive.json').read_text())['events']
    mouth = map_speakers(json.loads((out/'mouth.json').read_text())['frames'])
    lesson = json.loads(lesson_path.read_text())
    lines = {d['id']: d['text'] for d in lesson['dialogue']}
    sequences, visemes = build_viseme_timing(cues, lines)
    (out/'viseme-cues.json').write_text(json.dumps({'method': 'weighted IPA allocation; not forced alignment',
                                                 'sequences': sequences, 'timing': visemes}, indent=2))
    root, nodes, sleeve, palm, staff_arm, staff_palm, menu, glass, menu_grip, water_grip = build_scene(cfg)
    roles = ('traveler', 'staff')
    torso = {r: next(n for n in nodes[r] if n.get('fill') == ('url(#coat)' if r == 'traveler' else 'url(#uniform)')) for r in roles}
    brows = {r: next(n for n in nodes[r+'-head'].iter() if n.get('d') == 'M35 49Q48 41 59 49') for r in roles}
    body_samples = {r: [] for r in roles}; expressions = {r: [] for r in roles}
    levels = {r: 0.0 for r in roles}; expression_levels = {r: 0.0 for r in roles}
    shapes = {s: 0 for s in ('closed', 'small', 'wide', 'round', 'teeth')}
    counts = dict(mouth=0, blink=0, nod=0)
    audio = out/'audio/dialogue.wav'
    with wave.open(str(audio)) as wav:
        duration = wav.getnframes()/wav.getframerate()
    fps = 30; total = math.ceil(duration*fps)
    assert times[-1] <= duration+.002 and len(cues) == len(lines) == 6
    review_indices = {min(total-1, round((c['start']+c['end'])*fps/2)) for c in cues}
    review_indices.update(max(0, min(total-1, round(t*fps)+delta)) for t in times for delta in (-1, 0, 1))
    phases = Counter(); ik_errors = []; positions = []; states = []
    camera_x = 40.0; camera_samples = []
    import cairosvg
    for i in range(total):
        t = i/fps
        offsets = animate_characters(t, fps, torso, body_samples, mouth, expressive, levels, cues, visemes,
                                     lines, expression_levels, brows, expressions, shapes, nodes, counts)
        state = restaurant_state(t, times)
        ik_errors.append(apply_action(state, offsets, sleeve, palm, staff_arm, staff_palm, menu, glass, menu_grip, water_grip))
        cue = next((c for c in cues if c['start'] <= t < c['end']), None)
        target = 5 if cue and cue['speaker'] == 'traveler' else 75 if cue else 40
        camera_x += (target-camera_x)*(1-math.exp(-1/(fps*.4)))
        root.set('viewBox', f'{camera_x:.3f} 0 1840 1035')
        nodes['restaurant-far'].set('transform', f'translate({camera_x*.65:.3f} 0)')
        png = frames/f'frame-{i:06}.png'
        cairosvg.svg2png(bytestring=ET.tostring(root), write_to=str(png), output_width=1920, output_height=1080)
        if i in review_indices:
            (review/png.name).write_bytes(png.read_bytes())
        positions.append((state['guest_palm'],state['server_palm'])); phases[state['phase']] += 1; camera_samples.append(camera_x)
        states.append(dict(time=t, **state))
    assert {'menu','serve','release','water-ready','bill-request'} <= set(phases)
    assert max(ik_errors) < .001
    max_step = max(math.dist(x,y) for a,b in zip(positions,positions[1:]) for x,y in zip(a,b))
    assert max_step < 20
    assert all(s['glass']==(1030.,600.) for s in states if s['glass_owner']=='table')
    assert all(v > 0 for v in counts.values()) and shapes['closed'] > 0
    assert all(3 < max(v)-min(v) <= 3.60001 for v in body_samples.values())
    (out/'restaurant-states.json').write_text(json.dumps(states, indent=2))
    video = out/'daily-english-restaurant-ordering.mp4'
    srt = out/'audio/subtitles.srt'
    subprocess.run(['ffmpeg', '-y', '-framerate', str(fps), '-i', str(frames/'frame-%06d.png'), '-i', str(audio),
                    '-vf', "subtitles='"+str(srt).replace(':', r'\:')+"'", '-c:v', 'libx264', '-preset', 'fast',
                    '-pix_fmt', 'yuv420p', '-af', 'apad', '-t', str(total/fps), '-c:a', 'aac',
                    '-movflags', '+faststart', str(video)], check=True)
    probe = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(video)]))
    v = next(s for s in probe['streams'] if s['codec_type'] == 'video')
    aud = next(s for s in probe['streams'] if s['codec_type'] == 'audio')
    assert (v['width'], v['height'], v['r_frame_rate'], v['codec_name'], aud['codec_name']) == (1920, 1080, '30/1', 'h264', 'aac')
    assert int(v['nb_frames']) == total and abs(float(probe['format']['duration'])-duration) <= 1/fps
    assert float(aud['duration']) >= duration-1/fps
    subprocess.run(['ffmpeg', '-v', 'error', '-i', str(video), '-f', 'null', '-'], check=True)
    report = dict(status='passed', scene_id=args.scene, scene_version=args.scene_version,
                  character_version=cfg['character_version'], dialogue_lines=len(lines), fps=fps, frames=total,
                  resolution='1920x1080', video_codec='h264', audio_codec='aac', audio_duration_seconds=duration,
                  duration_seconds=float(probe['format']['duration']), bytes=video.stat().st_size,
                  sha256=hashlib.sha256(video.read_bytes()).hexdigest(), action_phase_frames=dict(phases),
                  ik_segment_max_error=max(ik_errors),
                  max_palm_step=max_step, animation_frame_counts=counts, mouth_shape_frames=shapes,
                  camera_pan_range=max(camera_samples)-min(camera_samples), review_keyframes=len(review_indices),
                  limitations=['Stylized two-bone arms and water placement; bill request only, no physical simulation.',
                               'Weighted IPA timing is approximate; visual and voice review pending.'])
    (out/'report.json').write_text(json.dumps(report, indent=2))
    print(json.dumps(report))


if __name__ == '__main__':
    main()
