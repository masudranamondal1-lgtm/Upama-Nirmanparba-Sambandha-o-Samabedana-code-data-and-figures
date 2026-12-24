"""Runs every analysis in order and makes all figures, in colour and in black and white.
Run it from VS Code with the Run button, or in the terminal:  python run_all.py
Results go to the folder out/: tables in out/data, pictures in out/figures."""
import os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(HERE, 'scripts')

# the order matters: s1 makes the table that the others read
ALL = ['s1_features.py', 's2_address.py', 's3_network.py', 's4_metaphor.py',
       's4b_direction_handcoded.py', 's6_affect.py', 's7_levels_agency.py',
       's9_chain.py', 's9b_robustness.py']
# these five draw pictures, so they run a second time in black-and-white mode
FIGURES = ['s2_address.py', 's3_network.py', 's6_affect.py', 's7_levels_agency.py', 's9_chain.py']

def run(name, bw):
    env = dict(os.environ, PYTHONHASHSEED='0', PYTHONUTF8='1', PYTHONIOENCODING='utf-8',
               BW='1' if bw else '0')
    label = name + (' (black and white)' if bw else '')
    print('\n' + '=' * 60 + '\n>>> ' + label + '\n' + '=' * 60, flush=True)
    t0 = time.time()
    r = subprocess.run([sys.executable, os.path.join(SCRIPTS, name)], env=env, cwd=SCRIPTS)
    if r.returncode != 0:
        sys.exit(f'\nStopped: {label} failed. Read the red error message above.')
    print(f'--- done in {time.time() - t0:.0f} seconds', flush=True)

for s in ALL:
    run(s, bw=False)
for s in FIGURES:
    run(s, bw=True)
print('\nAll done. Open the folder out/figures to see the pictures.')
