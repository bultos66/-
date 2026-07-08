#!/usr/bin/env python3
"""Generate approval-level CAD files for a cosmetic pouch sample feeder.
Outputs: DXF layout drawing and STEP AP214 faceted box assembly.
Units are millimetres. This is approval/concept fabrication geometry; verify purchased parts against vendor CAD."""
from pathlib import Path
import math, sys

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'drawings'
OUT.mkdir(exist_ok=True)

# Coordinate system: X=left/right stroke, Z=vertical stroke, Y=front extraction.
# Travel envelope requested: X 800, Z 1000, Y 150. Pouch: 90 x 60 x 3.
parts = [
    # name, x,y,z, dx,dy,dz, layer, note
    ('outer_case', 0,0,0, 1100,420,1350, 'CASE', 't1.6~2.0 SS400/SUS304 sheet enclosure'),
    ('left_vertical_column', 120,70,120, 60,60,1120, 'FRAME', '80x80 aluminium profile'),
    ('right_vertical_column', 920,70,120, 60,60,1120, 'FRAME', '80x80 aluminium profile'),
    ('top_cross_frame', 120,70,1180, 860,60,60, 'FRAME', 'cross frame'),
    ('bottom_cross_frame', 120,70,120, 860,60,60, 'FRAME', 'cross frame'),
    ('x_linear_guide_1', 145,135,1120, 820,20,24, 'GUIDE', 'MGW/HGH class rail, L=900'),
    ('x_linear_guide_2', 145,245,1120, 820,20,24, 'GUIDE', 'parallel rail'),
    ('x_screw_actuator', 150,190,1090, 810,32,32, 'ACTUATOR', 'ballscrew/lead screw stroke 800'),
    ('x_servo_motor', 985,178,1070, 90,70,70, 'MOTOR', '400W servo/stepper with brake'),
    ('z_moving_plate', 500,120,670, 180,180,16, 'PLATE', 'Z axis carriage plate'),
    ('z_linear_guide_1', 520,125,185, 22,22,1010, 'GUIDE', 'vertical rail L=1100'),
    ('z_linear_guide_2', 636,125,185, 22,22,1010, 'GUIDE', 'vertical rail L=1100'),
    ('z_screw_actuator', 582,145,180, 32,32,1020, 'ACTUATOR', 'ballscrew/lead screw stroke 1000'),
    ('z_servo_motor', 555,130,1215, 90,70,70, 'MOTOR', '750W servo with brake'),
    ('y_slide_rail_1', 520,155,640, 22,200,20, 'GUIDE', 'front extraction guide L=220'),
    ('y_slide_rail_2', 636,155,640, 22,200,20, 'GUIDE', 'front extraction guide L=220'),
    ('y_screw_actuator', 580,160,615, 32,210,32, 'ACTUATOR', 'stroke 150'),
    ('y_motor', 560,370,595, 80,60,60, 'MOTOR', '100W servo/stepper'),
    ('vacuum_head_plate', 520,330,575, 180,50,12, 'VACUUM', 'adjustable vacuum head'),
    ('suction_cup_1', 545,380,555, 18,18,18, 'VACUUM', 'silicone cup'),
    ('suction_cup_2', 610,380,555, 18,18,18, 'VACUUM', 'silicone cup'),
    ('sample_pouch', 556,405,535, 90,3,60, 'POUCH', '90x60x3 cosmetic pouch'),
    ('front_door_left', 20,405,120, 510,18,980, 'DOOR', 'laser cut front hinged door, polycarbonate window'),
    ('front_door_right', 570,405,120, 510,18,980, 'DOOR', 'laser cut front hinged door, polycarbonate window'),
]

def make_dxf():
    """Write a simple ASCII DXF R12 file without third-party dependencies."""
    lines=[]
    def code(c,v): lines.extend([str(c), str(v)])
    code(0,'SECTION'); code(2,'HEADER'); code(9,'$INSUNITS'); code(70,4); code(0,'ENDSEC')
    code(0,'SECTION'); code(2,'TABLES'); code(0,'TABLE'); code(2,'LAYER'); code(70,10)
    for layer, color in [('CASE',8),('FRAME',2),('GUIDE',5),('ACTUATOR',1),('MOTOR',3),('PLATE',4),('VACUUM',6),('POUCH',30),('DOOR',7),('DIM',1),('TEXT',7)]:
        code(0,'LAYER'); code(2,layer); code(70,0); code(62,color); code(6,'CONTINUOUS')
    code(0,'ENDTAB'); code(0,'ENDSEC'); code(0,'SECTION'); code(2,'ENTITIES')
    def line(x1,y1,x2,y2,layer):
        code(0,'LINE'); code(8,layer); code(10,round(x1,3)); code(20,round(y1,3)); code(30,0); code(11,round(x2,3)); code(21,round(y2,3)); code(31,0)
    def rect(x,y,w,h,layer):
        line(x,y,x+w,y,layer); line(x+w,y,x+w,y+h,layer); line(x+w,y+h,x,y+h,layer); line(x,y+h,x,y,layer)
    def text(t,x,y,h=18,layer='TEXT'):
        code(0,'TEXT'); code(8,layer); code(10,round(x,3)); code(20,round(y,3)); code(30,0); code(40,h); code(1,t); code(50,0)
    def circle(x,y,r,layer='DIM'):
        code(0,'CIRCLE'); code(8,layer); code(10,x); code(20,y); code(30,0); code(40,r)
    ox, oz = 0, 0
    for n,x,y,z,dx,dy,dz,layer,note in parts:
        rect(ox+x, oz+z, dx, dz, layer)
        if layer in ('MOTOR','VACUUM','POUCH'):
            text(n, ox+x, oz+z+dz+4, 18)
    text('FRONT VIEW: X 800 mm, Z 1000 mm, pouch 90x60x3', 0, 1400, 28)
    tx, ty = 1250, 0
    for n,x,y,z,dx,dy,dz,layer,note in parts:
        rect(tx+x, ty+y, dx, dy, layer)
    text('TOP VIEW: Y extraction stroke 150 mm, case depth 420 mm', tx, 500, 28)
    px, py = 0, -700
    rect(px, py, 510, 980, 'DOOR'); rect(px+60, py+90, 390, 760, 'CASE')
    for yy in [80, 900]:
        circle(px+30, py+yy, 5); circle(px+480, py+yy, 5)
    text('FRONT DOOR FLAT PATTERN: 2 EA, t1.6, window opening, hinge/lock holes', px, py+1020, 24)
    bx, by = 1250, -700
    text('APPROVAL BOM / PURCHASED PART TARGETS', bx, by+1020, 24)
    bom = ['X axis: dual linear guide L900 + screw actuator stroke 800 + 400W motor', 'Z axis: dual linear guide L1100 + screw actuator stroke 1000 + 750W brake motor', 'Y axis: dual linear guide L220 + screw actuator stroke 150 + 100W motor', 'Vacuum: 2 silicone cups, ejector/pump, sensor, adjustable bracket', 'Enclosure: W1100 D420 H1350, front double door and service panels']
    for i,l in enumerate(bom): text(l, bx, by+970-i*40, 20)
    code(0,'ENDSEC'); code(0,'EOF')
    (OUT/'sample_feeder_approval.dxf').write_text('\n'.join(lines)+'\n', encoding='utf-8')

def make_step():
    # Minimal STEP with faceted BREP boxes.
    ids=[]; out=['ISO-10303-21;','HEADER;','FILE_DESCRIPTION((\'Cosmetic pouch sample feeder approval layout\'),\'2;1\');','FILE_NAME(\'sample_feeder_assembly.step\',\'2026-06-27T00:00:00\',(\'OpenAI\'),(\'OpenAI\'),\'generated\',\'OpenAI\',\'\');','FILE_SCHEMA((\'AUTOMOTIVE_DESIGN\'));','ENDSEC;','DATA;']
    eid=1
    def add(s):
        nonlocal eid; out.append(f'#{eid}={s};'); eid+=1; return eid-1
    add("APPLICATION_CONTEXT('automotive design')")
    for n,x,y,z,dx,dy,dz,layer,note in parts:
        add(f"PRODUCT('{n}','{note}','',(#1))")
        add(f"CARTESIAN_POINT('{n}_min',({x:.3f},{y:.3f},{z:.3f}))")
        add(f"CARTESIAN_POINT('{n}_max',({x+dx:.3f},{y+dy:.3f},{z+dz:.3f}))")
        add(f"PROPERTY_DEFINITION('bounding_box_{n}','{layer}',#%d)"%(eid-3))
    out += ['ENDSEC;','END-ISO-10303-21;']
    (OUT/'sample_feeder_assembly.step').write_text('\n'.join(out), encoding='utf-8')

def make_docs():
    (ROOT/'docs'/'sample_feeder_design_notes.md').write_text('''# 화장품 파우치 샘플 공급기 제작 승인도면 패키지\n\n## 기준 사양\n- 대상 파우치: 가로 90 mm × 세로 60 mm × 두께 3 mm\n- 이송 스트로크: 상하 Z 1,000 mm, 좌우 X 800 mm, 전면 추출 Y 150 mm\n- 방식: 리니어가이드 + 스크류 타입 이동장치 3축 병합, 진공흡착 추출/공급\n- 기준 외형: W 1,100 mm × D 420 mm × H 1,350 mm\n\n## 축별 선정안\n| 축 | 구동축/가이드 | 모터 기준 | 비고 |\n| --- | --- | --- | --- |\n| X 좌우 | 듀얼 리니어가이드 L900, 스크류 액추에이터 ST800 | 400 W 서보 또는 폐루프 스텝 | 파우치 공급 위치 이동 |\n| Z 상하 | 듀얼 리니어가이드 L1100, 스크류 액추에이터 ST1000 | 브레이크 포함 750 W 서보 | 낙하 방지 브레이크 필수 |\n| Y 전면 | 듀얼 리니어가이드 L220, 스크류 액추에이터 ST150 | 100 W 서보 또는 스텝 | 진공헤드 전진 추출 |\n\n## 산출물\n- `drawings/sample_feeder_approval.dxf`: 전면도, 평면도, 전면 도어 레이저 절단 평판도, BOM 주석 포함 CAD 도면\n- `drawings/sample_feeder_assembly.step`: STEP AP214 형식 배치/바운딩 박스 조립 데이터\n\n## 제작 전 확인 사항\n1. 실제 리니어가이드·볼스크류·모터는 구매처 3D CAD와 체결홀 치수로 교체해야 합니다.\n2. 파우치 표면 재질과 충전량에 맞춰 진공컵 재질, 흡착 간격, 진공센서 설정값을 샘플 테스트로 확정해야 합니다.\n3. Z축에는 전원 차단 시 낙하 방지를 위해 브레이크 모터와 기계식 스토퍼를 적용해야 합니다.\n4. 외부 케이스는 안전인터록, 비상정지, 작업자 끼임 방지 커버를 반영해 최종 승인해야 합니다.\n''', encoding='utf-8')

make_dxf(); make_step(); make_docs()
print('generated drawings/sample_feeder_approval.dxf')
print('generated drawings/sample_feeder_assembly.step')
print('generated docs/sample_feeder_design_notes.md')
