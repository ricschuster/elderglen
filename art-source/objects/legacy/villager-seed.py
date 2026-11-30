# Villager seed (style target v8, note 99): the structure pass of objects/villager.png and
# objects/villager-side.png, a one character grid per pixel turned into px text. Run once
# (python3 objects/legacy/villager-seed.py front.txt side.txt, then px png); the PNGs are
# the source from then on and are not rewritten from here.
import sys
KEY = {
 '.':'..',
 'O':'h0','d':'h1','H':'h2','h':'h3','k':'h4','K':'h5',
 '1':'s0','m':'s1','S':'s2','s':'s3','l':'s4','L':'s5',
 'D':'c0','B':'c1','b':'c2','r':'c3','R':'c4','q':'c5',
 'x':'n0','y':'n1','z':'n2','a':'n3','A':'n4',
}
def conv(rows, out):
    assert len(rows)==32, len(rows)
    for i,r in enumerate(rows): assert len(r)==16,(i,r,len(r))
    with open(out,'w') as f:
        f.write('# px size=16x32 region=0,0,16,32\n')
        for y,r in enumerate(rows): f.write(f"{y:3d} "+''.join(KEY[c] for c in r)+'\n')
FRONT = """
................
.....OOOOOO.....
...OOkKKkhhOO...
..OkKKkhhhhhhO..
.OkKkhhhhhhhqRO.
.OkkhhhhhhhhRBO.
.OkhhhhhhhhhhHO.
.OhhHhhHhhhHhHO.
.OhdLllllllsdHO.
.OhHlddlllddsHO.
.OhHlAOllsOAsHO.
.OhHlAOllsOAsHO.
.OhHlRllmssRsHO.
.OhHdlllsssSdHO.
.OhHd11SS11dhHO.
.OhHDBbzzbBDhHO.
..OOrrbaabbBOO..
.DRDrbaAAabBDBD.
.DrDrbaAAabBDBD.
.1lDrbaAAabBDS1.
.1sDKkKkkkkkDS1.
.1lDrbaAAabBDm1.
.11DrbaAAabBD11.
..DrrbaAAabBBD..
..DrbbaAAabbBD..
..DrbbaAaabbBD..
.DrbBbayyabBbBD.
.DrbbBbbbbBbbBD.
..DDDDDDDDDDDD..
....1s1..1S1....
....OdO..OdO....
...OHdO..OddO...
""".strip().split('\n')
SIDE = """
................
.....OOOOOO.....
...OOkKKkhhO....
..OkKKkhhhhhO...
.OkKkhhhhhhhhO..
.OkkhhhhhhhhhO..
.OkhhhhhhhhhhO..
.OHhhhhhhdhdhdO.
.OHhhhhHdlLlls1.
.OHhhhhHHllldd1.
.OHhhhhHdllsAO1.
.OHHhhhHdlllAOs1
.OHHhhHdSlRlss1.
..OHdHHdSlsm11..
..OHHHHHdSS1....
...OHHHdDS1.....
...OHBbrrbaD....
....DBbRRbaD....
....DBbDDbAD....
....DBblsbAD....
....DKklsKkD....
....DBblsbaD....
....DBb11baD....
....DBbbbbaaD...
....DBbbbbaaD...
...DBbbbbbbaD...
...DBbBbbbbyD...
...DBbbBbbbbbD..
....DDDDDDDDDD..
.....1S1.1S1....
.....OdO.OdO....
.....OdHOOdHO...
""".strip().split('\n')
conv(FRONT, sys.argv[1]); conv(SIDE, sys.argv[2])
