# Round 5: the character clips without the drawn mouth. Keeps the intro retime so a longer voice never meets a frozen frame.
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); from nv_env import EDIT, h264
import os, subprocess, sys
sys.path.insert(0, os.environ.get('NV_MOTION_DIR') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'video-ad-editor', 'motion'))
import voice as V
C = EDIT + '/char/'
def out(src, dst, voice, vf):
    d = V.decode(voice).shape[0] / V.SR + 0.4
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-filter_complex', vf, '-map', '[v]', '-t', f'{d:.3f}', '-an',
                    *h264(17), '-pix_fmt', 'yuv420p', '-r', '30', dst], check=True)
    print(dst, round(d, 2))
HEAD = "[0:v]fps=30,scale=1920:1080,split[a][b];[a]trim=0:5.57,setpts=PTS/0.63[x];[b]trim=5.57,setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration=6[y];[x][y]concat=n=2:v=1[v]"
out(C + 'intro_cart.mp4', C + 'intro_talk.mp4', 'vo/i1.wav', HEAD)
out(C + 'outro_cart.mp4', C + 'outro_talk.mp4', 'vo/e1.wav', "[0:v]fps=30,scale=1920:1080,tpad=stop_mode=clone:stop_duration=6[v]")
