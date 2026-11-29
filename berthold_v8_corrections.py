"""Stage 30: two corrected V8 lines; original Stage 29 WAVs stay immutable."""
import argparse
import berthold_v8_phrases as phrases

phrases.ROOT=phrases.v.ROOT/"stage30-corrections"
phrases.JOBS=(
    ("v8-hej-pause","Hej, hej! Ty!"),
    ("v8-nie-wolaj-go","Nie musisz go wołać, nie potrzebujemy go tutaj"),
)
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("command",choices=("render","listen","asr"))
    a=p.parse_args()
    {"render":phrases.render,"listen":phrases.listen,"asr":phrases.asr}[a.command]()
