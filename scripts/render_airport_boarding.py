"""S46 boarding video: shared v1 characters/speech, boarding-specific props."""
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

from boarding_motion import action_times, boarding_state, elbow, mix, SCANNER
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
    card = add(root, 'g', id='boarding-pass-prop')
    add(card, 'rect', width=100, height=40, rx=4, fill='#fff9e9', stroke='#31576a', stroke_width=2)
    add(card, 'rect', width=20, height=40, fill='#83b8c5')
    add(card, 'path', d='M28 10H55M28 20H58M28 30H50', stroke='#31576a', stroke_width=2)
    for x in range(65, 91, 3):
        add(card, 'path', d=f'M{x} 7V33', stroke='#203e51', stroke_width=1 if x%2 else 2)
    grip = add(root, 'g', id='boarding-pass-grip')
    for y in (12, 20, 28):
        add(grip, 'path', d=f'M-4 {y}Q7 {y-6} 16 {y}', fill='none', stroke='#dca17d',
            stroke_width=5, stroke_linecap='round')
    return root, nodes, sleeve, palm, staff_arm, staff_palm, card, grip


def apply_action(state, offsets, sleeve, palm, staff_arm, staff_palm, card, grip):
    # IK endpoints are in character coordinates; card/grip are world coordinates.
    x, y = state['palm']
    shoulder = (103, 211+offsets['traveler'])
    target = (x-520, y-320)
    joint = elbow(shoulder, target, 135, 120, 1)
    sleeve.set('d', f'M{shoulder[0]} {shoulder[1]}L{joint[0]} {joint[1]}L{target[0]} {target[1]}')
    palm.set('cx', str(target[0])); palm.set('cy', str(target[1]))
    shoulder_s = (95, 245+offsets['staff'])
    hand_s = mix((112, 400), (260, 255), state['point'])
    joint_s = elbow(shoulder_s, hand_s, 95, 80, -1)
    staff_arm.set('d', f'M{shoulder_s[0]} {shoulder_s[1]}L{joint_s[0]} {joint_s[1]}L{hand_s[0]} {hand_s[1]}')
    staff_palm.set('cx', str(hand_s[0])); staff_palm.set('cy', str(hand_s[1]))
    transform = f'translate({state["pass"][0]} {state["pass"][1]})'
    card.set('transform', transform); grip.set('transform', transform)
    return math.dist((float(palm.get('cx'))+520, float(palm.get('cy'))+320), state['palm'])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--scene', choices=['airport-boarding'], default='airport-boarding')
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
    expressive = json.loads((out/'expressive.json').read_text())['events']
    mouth = json.loads((out/'mouth.json').read_text())['frames']
    lesson = json.loads(lesson_path.read_text())
    lines = {d['id']: d['text'] for d in lesson['dialogue']}
    sequences, visemes = build_viseme_timing(cues, lines)
    (out/'viseme-cues.json').write_text(json.dumps({'method': 'weighted IPA allocation; not forced alignment',
                                                 'sequences': sequences, 'timing': visemes}, indent=2))
    root, nodes, sleeve, palm, staff_arm, staff_palm, card, grip = build_scene(cfg)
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
    assert times[-1] < duration and len(cues) == len(lines) == 8
    review_indices = {min(total-1, round((c['start']+c['end'])*fps/2)) for c in cues}
    review_indices.update(max(0, min(total-1, round(t*fps)+delta)) for t in times for delta in (-1, 0, 1))
    phases = Counter(); scan_errors = []; grip_errors = []; positions = []; states = []
    camera_x = 40.0; camera_samples = []
    import cairosvg
    for i in range(total):
        t = i/fps
        offsets = animate_characters(t, fps, torso, body_samples, mouth, expressive, levels, cues, visemes,
                                     lines, expression_levels, brows, expressions, shapes, nodes, counts)
        state = boarding_state(t, times)
        grip_errors.append(apply_action(state, offsets, sleeve, palm, staff_arm, staff_palm, card, grip))
        if state['phase'] == 'scan':
            scan_errors.append(math.dist(state['barcode'], SCANNER))
        nodes['scanner-light'].set('fill', '#6fde9e' if state['accepted'] else '#f1cb7a')
        nodes['scanner-light'].set('opacity', str(.6+.4*math.sin(t*12)**2) if state['phase'] == 'scan' else '1')
        cue = next((c for c in cues if c['start'] <= t < c['end']), None)
        target = 5 if cue and cue['speaker'] == 'traveler' else 75 if cue else 40
        camera_x += (target-camera_x)*(1-math.exp(-1/(fps*.4)))
        root.set('viewBox', f'{camera_x:.3f} 0 1840 1035')
        nodes['gate-far'].set('transform', f'translate({camera_x*.65:.3f} 0)')
        nodes['gate-aircraft'].set('transform', f'translate({t*1.5:.3f} 0)')
        png = frames/f'frame-{i:06}.png'
        cairosvg.svg2png(bytestring=ET.tostring(root), write_to=str(png), output_width=1920, output_height=1080)
        if i in review_indices:
            (review/png.name).write_bytes(png.read_bytes())
        positions.append(state['palm']); phases[state['phase']] += 1; camera_samples.append(camera_x)
        states.append(dict(time=t, **state))
    assert set(phases) == {'hold', 'present', 'scan', 'return', 'ready'}
    assert scan_errors and max(scan_errors) < .001 and max(grip_errors) < .001
    max_step = max(math.dist(a, b) for a, b in zip(positions, positions[1:]))
    assert max_step < 15 and all(s['owner'] == 'traveler' for s in states)
    assert all(v > 0 for v in counts.values()) and shapes['closed'] > 0
    assert all(3 < max(v)-min(v) <= 3.60001 for v in body_samples.values())
    (out/'boarding-states.json').write_text(json.dumps(states, indent=2))
    video = out/'daily-english-airport-boarding.mp4'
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
                  scan_contact_max_error=max(scan_errors), pass_grip_max_error=max(grip_errors),
                  max_palm_step=max_step, animation_frame_counts=counts, mouth_shape_frames=shapes,
                  camera_pan_range=max(camera_samples)-min(camera_samples), review_keyframes=len(review_indices),
                  limitations=['Stylized two-bone arms and scanner contact, no physical simulation.',
                               'Weighted IPA timing is approximate; visual and voice review pending.'])
    (out/'report.json').write_text(json.dumps(report, indent=2))
    print(json.dumps(report))


if __name__ == '__main__':
    main()
