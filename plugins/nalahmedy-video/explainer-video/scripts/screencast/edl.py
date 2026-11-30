# Edit decision list: for each VO line, the screen pieces that play under it.
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); from nv_env import EDIT
# piece = (source, t0, t1, roi)   roi in the 1456x819 screenshot frame (x, y, w, h), None = full frame
REC = EDIT + '/rec/'
RAW = EDIT + '/media/talk.mkv'
AFT = EDIT + '/render/after.mp4'
AF2 = EDIT + '/render/after2.mp4'
TOP = (14, 10, 1135, 638)        # ddagrab shots: everything left of the Claude panel
TL = (14, 173, 1135, 638)       # ddagrab shots: viewer bottom + timeline + keyframe tray
FULL = None
INS = (640, 20, 816, 459)      # window shots: viewer + inspector
INSR = (856, 20, 600, 338)     # window shots: inspector close-up
DLG = (400, 220, 660, 371)     # subtitle dialog
S = lambda n: REC + n + '.ts'

EDL = {
 # hook
 'h1': {'p': [(RAW, 0, 6.4, None)], 'ov': ['tag_raw']},
 'h2': {'p': [(AF2, 0.2, 5.4, None)], 'ov': ['tag_after']},
 'h3': {'p': [(S('s10_retime'), 26, 36, TL), (S('r13b_text'), 18, 52, INS), (S('r14_subs'), 108, 125, INS), (S('s10_retime'), 140, 156, TL)], 'ov': ['tag_claude'], 'maxspeed': 12},
 'h4': {'p': [], 'card': 'title'},
 # basics
 'i1': {'p': [(AF2, 12.3, 15.8, None), (AF2, 23.5, 26.5, None), (AF2, 35.0, 38.5, None), (AF2, 39.0, 43.5, None)], 'char': EDIT + '/char/intro_cart.mp4'},
 'u1': {'p': [(S('r01_ui'), 0, 3, FULL), (S('r01_ui'), 3, 6, (0, 40, 600, 338)), (S('r01_ui'), 6, 8.5, (450, 40, 780, 439)), (S('r01_ui'), 8.5, 11, INSR), (S('r01_ui'), 11, 14, (0, 300, 1456, 819))], 'ov': ['ch1', 'co_u1'], 'maxspeed': 1},
 'u2': {'p': [(S('s02_drag'), 3.0, 9.0, TOP)]},
 'u3': {'p': [(S('s03_jkl'), 4.5, 16.0, TOP)], 'ov': ['co_u3']},
 'c1': {'p': [(S('s04_cut'), 5.8, 8.2, TL), (S('s04_cut'), 17.8, 26.5, TOP)], 'ov': ['ch2', 'co_c1']},
 'c2': {'p': [(S('s05_ripple'), 5.8, 7.6, TL), (S('s05_ripple'), 11.8, 20.2, TOP)], 'ov': ['co_c2']},
 'c3': {'p': [(S('s07b_blade'), 4.0, 7.2, TL), (S('s07b_blade'), 12.2, 17.2, TOP)], 'ov': ['co_c3']},
 'c4': {'p': [(S('s08_append'), 4.0, 9.2, TOP), (S('s09_gaps'), 3.9, 8.6, TOP)], 'ov': ['co_c4']},
 'cta1': {'p': [(AF2, 2.0, 10.6, None)], 'card': 'yt'},
 # speed ramp + keyframes
 's1': {'p': [(S('s10_retime'), 2, 9, TL), (S('s10_retime'), 26, 37, TL)], 'ov': ['ch3', 'co_s1'], 'cotop': True},
 's2': {'p': [(S('s10_retime'), 52, 58.5, TL), (S('s10_retime'), 77, 83, TL), (S('s10_retime'), 92, 101, TL)], 'ov': ['co_s2'], 'cotop': True},
 's3': {'p': [(S('s10_retime'), 103, 113, TL), (S('s10_retime'), 113, 120, TL)], 'cotop': True},
 's4': {'p': [(S('s10_retime'), 132, 137, TL), (S('s10_retime'), 144, 150, TL), (S('s10_retime'), 153, 158, TL), (S('s10_retime'), 166, 177, TL)], 'ov': ['co_s4'], 'cotop': True},
 's5': {'p': [(S('r10_optflow'), 3.0, 14.0, INSR)], 'ov': ['co_s5']},
 's6': {'p': [(AFT, 37.6, 44.5, (0, 279, 960, 540))], 'minvis': 6.9},
 'k1': {'p': [(S('r12_keyframe'), 7.0, 13.5, INS)], 'ov': ['ch4', 'co_k1']},
 'k2': {'p': [(S('r12_keyframe'), 13.5, 21.5, INS)]},
 # arabic text + subtitles
 't1': {'p': [(S('r13b_text'), 4, 21, FULL)], 'ov': ['ch5', 'co_t1']},
 't2': {'p': [(S('r13b_text'), 21, 27, INS), (S('r13b_text'), 36, 43, INS), (S('r13b_text'), 46, 53, INS)], 'ov': ['co_t2']},
 't3': {'p': [(S('r13b_text'), 56, 60, FULL), (S('r13b_text'), 64, 81, INS)], 'ov': ['co_t3']},
 'b1': {'p': [(S('s14_subs'), 2, 21, DLG)], 'ov': ['ch6', 'co_b1']},
 'b2': {'p': [(S('s14_subs'), 21, 31, DLG), (S('s14_subs'), 33, 38, DLG), (S('r14_subs'), 42, 47, INS)], 'ov': ['co_b2']},
 'b3': {'p': [(S('r14_subs'), 56, 66, INS), (S('r14_subs'), 110, 117, INS)]},
 'b4': {'p': [(S('r14c_kloud'), 1.5, 7.5, INS), (S('r14c_kloud'), 7.5, 14.5, INS)], 'ov': ['co_b4']},
 'b5': {'p': [(S('r14_subs'), 140, 153, (380, 330, 870, 489))]},
 # transitions, pip, end
 'cta2': {'p': [(S('s15_trans'), 0.5, 3.5, TOP)], 'ov': ['claude']},
 'r1': {'p': [(S('s15_trans'), 3.5, 16.5, TOP)], 'ov': ['ch7', 'co_r1']},
 'r2': {'p': [(S('s15_trans'), 18.0, 30.0, TL), (S('s15_trans'), 33.0, 40.0, TOP)], 'ov': ['co_r2']},
 'p1': {'p': [(S('r16b_pip'), 1.5, 8, FULL), (S('r16b_pip'), 10, 17, FULL), (S('r16b_pip'), 18, 25.5, INS)], 'ov': ['co_p1']},
 'e1': {'p': [], 'char': EDIT + '/char/outro_cart.mp4', 'ov': ['endtext']},
}

HL = {'u2': {0: (318, 92)}, 'c1': {0: (386, 336), 1: (170, 86)}, 'c2': {0: (260, 540), 1: (137, 249)}, 'c3': {0: (539, 310), 1: (1300, 540)}, 'c4': {0: (1400, 540), 1: (136, 260)}, 's1': {0: (1113, 277), 1: (1082, 566)}, 's2': {0: (978, 709), 1: (1138, 621), 2: (1249, 708)}, 's3': {1: (662, 721)}, 's4': {0: (636, 741), 2: (690, 700)}, 's5': {0: (1350, 209)}, 'k1': {0: (1423, 110)}, 'k2': {0: (1423, 110)}, 't1': {0: (138, 148)}, 't2': {0: (1362, 252), 2: (1327, 179)}, 't3': {1: (1314, 171)}, 'b1': {0: (757, 338)}, 'b2': {0: (683, 354)}, 'b3': {0: (1353, 235), 1: (1307, 255)}, 'b4': {0: (1350, 95), 1: (1319, 151)}, 'b5': {0: (880, 378)}, 'r1': {0: (151, 106)}, 'r2': {0: (626, 500)}, 'p1': {0: (166, 91), 1: (157, 113), 2: (1300, 229)}}
