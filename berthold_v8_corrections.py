"""Stage 30: two corrected V8 lines; original Stage 29 WAVs stay immutable."""
import argparse
import berthold_v8_phrases as phrases

JOBS=(
    ("v8-hej-pause","Hej, hej! Ty!"),
    ("v8-nie-wolaj-go","Nie musisz go wołać, nie potrzebujemy go tutaj"),
)
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("command",choices=("render","listen","asr"))
    p.add_argument("--third-only",action="store_true",help="Render corrected third line separately after partial run")
    a=p.parse_args()
    phrases.ROOT=phrases.v.ROOT/("stage30-third" if a.third_only else "stage30-corrections")
    phrases.JOBS=JOBS[1:] if a.third_only else JOBS
    {"render":phrases.render,"listen":phrases.listen,"asr":phrases.asr}[a.command]()
