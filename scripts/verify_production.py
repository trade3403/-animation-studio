"""Independent verification of all four production deliverables."""
import hashlib
import json
import math
import re
import subprocess
from scene_config import ROOT, load_scene
from render_scene_batch import RENDERERS

def verify_report(report, scene, video, cues, expected):
    if (report['status'],report['scene_id'],report['scene_version'],report['character_version']) != ('passed',scene,'v1','v1'):
        raise ValueError('identity mismatch')
    if report['bytes'] != len(video) or report['sha256'] != hashlib.sha256(video).hexdigest():
        raise ValueError('integrity mismatch')
    if len(cues)!=expected or [c['dialogue_id'] for c in cues]!=[f'd{i+1}' for i in range(expected)]:
        raise ValueError('cue coverage mismatch')
    if any(not math.isfinite(c['start']) or not math.isfinite(c['end']) or c['start']<0 or c['end']<=c['start'] for c in cues) or any(a['end']>b['start'] for a,b in zip(cues,cues[1:])):
        raise ValueError('cue timing mismatch')
    if cues[-1]['end']>report['duration_seconds']+.034:
        raise ValueError('truncated dialogue')

def verify(root=ROOT):
    batch=json.loads((root/'scene-batch-report.json').read_text())
    if len(batch)!=len(RENDERERS) or {r['scene'] for r in batch}!=set(RENDERERS) or any(r['status']!='passed' for r in batch):
        raise ValueError('incomplete batch')
    result=[]
    for scene,(_,filename) in RENDERERS.items():
        cfg=load_scene(scene,'v1',root)
        out=root/cfg['output']
        video=out/filename
        report=json.loads((out/'report.json').read_text())
        lesson=json.loads((root/cfg['lesson']).read_text())
        cues=json.loads((out/'speaker-cues.json').read_text())
        expected=len(lesson['dialogue'])
        verify_report(report,scene,video.read_bytes(),cues,expected)
        if next(r for r in batch if r['scene']==scene)['sha256']!=report['sha256']:
            raise ValueError('batch hash mismatch')
        srt=(out/'audio/subtitles.srt').read_text()
        if len(re.findall(r'^\d{2}:\d{2}:\d{2},\d{3} --> ',srt,re.M))!=expected:
            raise ValueError('subtitle coverage mismatch')
        probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(video)]))
        v=next(s for s in probe['streams'] if s['codec_type']=='video')
        a=next(s for s in probe['streams'] if s['codec_type']=='audio')
        if (v['width'],v['height'],v['r_frame_rate'],v['codec_name'],a['codec_name'],int(v['nb_frames']))!=(1920,1080,'30/1','h264','aac',report['frames']):
            raise ValueError('media contract mismatch')
        if abs(float(probe['format']['duration'])-report['duration_seconds'])>.034 or float(a['duration'])<cues[-1]['end']-.034:
            raise ValueError('media duration mismatch')
        subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(video),'-f','null','-'],check=True)
        result.append(dict(scene=scene,sha256=report['sha256'],frames=report['frames'],subtitle_count=expected,status='passed'))
    return result

if __name__=='__main__':
    output=ROOT/'production-verification.json'
    output.unlink(missing_ok=True)
    result=verify()
    output.write_text(json.dumps(result,indent=2))
    print(json.dumps(result))
