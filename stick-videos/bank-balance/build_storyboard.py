"""Storyboard for 'What if everyone could see your bank balance?' (Iffingo, ~8.5 min).

Written with the viral-video-loops method: every line closes a loop and opens the next.
Every figure and close-up carries its live bank balance as a floating tag (green, or red when negative).
TAG holds each character's current number; C() and face() stamp it on automatically. tag_to/tag_at flip a number on screen.
Extra fields read only by the aiTrends bridge (tools/build_shots.py): set, sfx, mood, glitch, alarm.
Also writes SCRIPT_BODY.md, the readable script.
"""
import json
TAG = {"you": "?"}
def _tag(who, k):
    if "tag" not in k and TAG.get(who): k["tag"] = TAG[who]
    return k
def C(who, x, **k): return dict(who=who, x=x, **_tag(who, k))
S = []
def shot(line, **k): S.append(dict(line=line, **k))
card = lambda line, heading, icon, **k: shot(line, scene="card", heading=heading, icon=icon, **k)
paper = lambda line, title, **k: shot(line, scene="paper", title=title, hide_title=True, **k)
def phone(line, frm, text, set_="bedroom", **k): shot(line, scene="warm", set=set_, icon={"kind": "phone", "from": frm, "text": text}, **k)
def B(who, text, **k): return dict(who=who, text=text, speak=True, **k)
def face(who, f="neutral", scene="office", line="", **k):
    cu = _tag(who, dict(who=who, x=0.5, face=f))
    for key in ("facing", "label", "tag", "tag_to", "tag_at"):
        if key in k: cu[key] = k.pop(key)
    shot(line, scene=scene, closeup=cu, **k)

# ================= HOOK — 7:00
shot("At seven A.M. tomorrow, a number appears above every head on Earth.", scene="warm", clock="7:00 AM", cast=[C("you", 0.55, face="sleepy", tag_to="-$2,960", tag_at=2.2)], mood=("mystery", 0.4))
TAG["you"] = "-$2,960"
face("you", "shocked", "warm", "Yours is red.", camera="punch", sfx=[(0.0, "stinger", -8)])
card("Minus two thousand, nine hundred and sixty dollars.", "", {"kind": "number", "text": "-$2,960|YOUR NUMBER"}, alarm=True)
paper("And everyone can see it.", "Everyone can *see* it.")
card("It's your bank balance. Your real one. Live, to the cent.", "Your *bank balance*", "chart_down")
card("Your boss's. Your neighbor's. The stranger on the bus. Everyone's money, floating in the air.", "*Everyone's* money", {"kind": "crowd", "color": "#e0475b"})
face("you", "worried", "warm", "And before midnight, you'll find out the person you love has been hiding a number of her own.", camera="push")
paper("And it's not the number you'd expect.", "What if everyone could see your *bank balance*?", sfx=[(0.0, "impact", -8)])

# ================= WHY RED
face("you", "nervous", "warm", "First question. Why is yours red?")
card("Because last night, you spent every dollar you had, and three thousand you didn't, on this.", "*Every* dollar", {"kind": "ring"})
card("A ring. Tonight, at dinner, you're asking Riley to marry you.", "*Tonight*", {"kind": "heart"})
face("you", "worried", "warm", "She doesn't know about the ring. But in about five hours, she's going to see that number.")
phone("Your phone is already buzzing. Your mom.", "Mom", "Honey, why is your number RED?? Call me.", set_="bedroom", clock="7:12 AM")
phone("Your landlord.", "Landlord", "Rent is due Friday. Just a reminder. 🙂", set_="bedroom")
phone("And forty one messages in the family group chat. Your uncle has posted a screenshot of your head.", "Family Chat", "41 new messages", set_="bedroom")
card("Hashtag what's your number is trending in a hundred and ninety countries.", "#WhatsYourNumber", {"kind": "globe"})

# ================= RULES
card("By seven thirty, you've figured out the rules.", "The *rules*", {"kind": "number", "text": "3|RULES"})
card("Rule one. Everyone sees everyone's. You can't hide it. Hats don't work. You tried.", "Rule *one*", {"kind": "text", "text": "1"})
card("Rule two. It's live. Buy a coffee, and you watch it drop.", "Rule *two*", {"kind": "text", "text": "2"})
card("Rule three. Nobody knows why it happened. Or when it stops. Scientists are on the news. They look just as confused as you.", "Rule *three*", {"kind": "xstamp", "text": "OFF"})

# ================= BUS STOP — 7:40
TAG.update(kid="$12", suitman="-$212,400", grandma="$4,800,000")
shot("Seven forty. The bus stop.", scene="street", clock="7:40 AM", cast=[C("kid", 0.18, face="happy"), C("suitman", 0.4, face="smirk"), C("grandma", 0.62, face="smile"), C("you", 0.85, facing=-1, face="nervous")], mood=("playful", 0.4))
face("suitman", "smirk", "street", "The man in the expensive suit, with the gold watch? Minus two hundred and twelve thousand.")
face("suitman", "nervous", "street", bubbles=[B("suitman", "Stop looking at me. It's a lease.")])
face("grandma", "smile", "street", "The grandma next to him, cutting coupons out of the newspaper? Four point eight million.")
face("grandma", "happy", "street", bubbles=[B("grandma", "A dollar saved is a dollar saved, sweetie.")])
face("kid", "joy", "street", "And the kid has twelve dollars. He has never been prouder of anything in his life.")
card("Nobody's number looks like what you'd guess.", "Nothing *matches*", {"kind": "text", "text": "?"})

# ================= COFFEE — 8:10
TAG["jo"] = "$3,200,000"
shot("Eight ten. Coffee. Your barista, Jo. The one who draws a smiley face on your cup.", scene="city", clock="8:10 AM", cast=[C("jo", 0.38, face="happy", pose="wave"), C("you", 0.66, facing=-1, face="happy")])
face("jo", "joy", "city", "Three point two million dollars.", camera="punch", sfx=[(0.0, "stinger", -10)])
face("jo", "smile", "city", bubbles=[B("jo", "I sold an app when I was twenty two. I just like making coffee.")])
face("you", "nervous", "city", "You pay for your coffee. Five dollars. And the whole line watches your number get worse.", tag_to="-$2,965", tag_at=2.6)
face("jo", "smile", "city", bubbles=[B("jo", "Put that away. This one's on me.")])

# ================= OFFICE — 9:00
TAG.update(mike="$2,340", dana="$18,900", boss="-$61,000")
shot("Nine A.M. The office has gone very, very quiet.", scene="office", clock="9:00 AM", cast=[C("mike", 0.2, face="surprised"), C("dana", 0.42, face="neutral"), C("you", 0.64, face="nervous"), C("boss", 0.86, facing=-1, face="sad")])
face("mike", "surprised", "office", bubbles=[B("mike", "Dude. Why is your number red?")])
face("you", "nervous", "office", "Everyone's thinking it. Mike's the only one who says it.")
face("boss", "sad", "office", "But nobody looks at you for long. Because Greg, your boss, the man who drives a convertible, is minus sixty one thousand.", camera="push")
face("dana", "smirk", "office", bubbles=[B("dana", "I heard he gambles.")])
card("By nine fifteen, there are three rumors. By nine thirty, there are eleven.", "", {"kind": "number", "text": "11|RUMORS"})
face("boss", "sad", "office", "Greg locks himself in his office.")
face("mike", "neutral", "office", "At ten, Mike walks over to your desk. He doesn't say anything. He just holds up his phone.")
phone("", "Mike", "Sent you $500. Pay me back whenever. Or don't.", set_="office")
face("you", "smile", "office", "Five hundred dollars. From a guy with two thousand, three hundred and forty. You send it straight back.")
face("mike", "smile", "office", bubbles=[B("mike", "Worth a try. Whatever it is, man, I've got you.")])
face("you", "smirk", "office", "And right now, you're doing the math on your own number. Who'd be surprised. Who'd be disappointed. Hold that thought.")

# ================= NOON — the world sorts itself
shot("Twelve P.M. And the world has already changed.", scene="city", clock="12:00 PM", cast=[C("you", 0.5, face="worried")], mood=("tension", 0.4))
card("Restaurants seat people by their number.", "Seated by *number*", "crowd")
card("Landlords raise the rent on anyone in green.", "Rent *goes up*", "chart_up")
card("A man with forty million dollars can't walk ten steps without someone asking him for a loan.", "", {"kind": "number", "text": "$40M|AND 300 NEW FRIENDS"})
card("Dating apps add the number to every profile. By lunch, it's the only thing anyone looks at.", "Swipe by *number*", {"kind": "heart"})
card("And half the people you know have stopped spending money. Because now, everyone is watching.", "Nobody *spends*", "chart_down")
face("you", "smirk", "city", "And if you think you'd be fine, ask yourself one question. Who would you not want seeing yours?")
TAG["host"] = "$7,450"
shot("You meet Riley at your favorite restaurant. The host looks at your number.", scene="kitchen", cast=[C("host", 0.36, face="smirk", pose="hips"), C("you", 0.66, facing=-1, face="happy")])
face("host", "smirk", "kitchen", bubbles=[B("host", "Sorry. We're fully booked.")])
face("you", "sad", "kitchen", "There are eleven empty tables behind him.")

# ================= LUNCH — 12:30, the mutual shock
TAG["riley"] = "?"
shot("So you eat on a bench outside. And Riley walks up.", scene="street", clock="12:30 PM", cast=[C("riley", 0.3, face="smile", pose="wave", from_x=0.05), C("you", 0.68, facing=-1, face="nervous")], mood=("mystery", 0.45))
face("riley", "smile", "street", "Three years together. You've never once talked about money.")
face("riley", "neutral", "street", "One point four million dollars.", tag_to="$1,400,000", tag_at=0.3, camera="punch", sfx=[(0.2, "stinger", -6)])
TAG["riley"] = "$1,400,000"
card("Riley. Who splits every bill. Who drives a fourteen year old car. Who told you she was saving for a couch.", "", {"kind": "number", "text": "$1.4M|RILEY"})
face("you", "shocked", "street", "She has never said a word.", camera="punch")
face("riley", "worried", "street", "And she's staring at your number the same way you're staring at hers.")
face("riley", "worried", "street", bubbles=[B("riley", "Is there something you're not telling me?")])
face("riley", "worried", "street", bubbles=[B("riley", "Since when are you in debt? Is it gambling? Is it a loan? Is it someone else?")])
face("you", "nervous", "street", "There is. A ring. In your pocket. That you can't tell her about for ten more hours.")
face("you", "nervous", "street", bubbles=[B("you", "No. Is there something you're not telling me?")])
face("riley", "neutral", "street", bubbles=[B("riley", "I have to get back to work.")])
paper("She's never left lunch early. Not once.", "She *left*.")
face("you", "worried", "street", "And now you're the one wondering. What else hasn't she told you? Where did a nurse get a million dollars?")
face("you", "scared", "street", "Is there someone else? Has she been planning to leave?", camera="push")

# ================= PARK — 1:00, Walt
TAG["walt"] = "$9,400,000"
shot("One P.M. You walk it off in the park. There's a man on the bench in a torn coat, with a cardboard sign.", scene="street", clock="1:00 PM", cast=[C("walt", 0.4, face="neutral", pose="sit"), C("you", 0.7, facing=-1, face="sad", from_x=0.95)], mood=("calm", 0.35))
face("walt", "neutral", "street", "His sign says, spare change. His number says nine point four million.", camera="punch", sfx=[(0.0, "stinger", -10)])
card("Richer than everyone in your office. Combined. Times ten.", "", {"kind": "number", "text": "$9.4M|ON A PARK BENCH"})
face("you", "confused", "street", "Everyone walks past him. Why would they stop?")
face("you", "smile", "street", "You give him five dollars anyway. You don't really know why.", tag="-$2,960", tag_to="-$2,965", tag_at=2.4)
TAG["you"] = "-$2,965"
face("walt", "joy", "street", bubbles=[B("walt", "Huh. You're the first person today who looked at me, not above me.")])
face("walt", "smile", "street", bubbles=[B("walt", "Come back tonight, kid. I'll tell you why I sit here.")])
paper("", "Why does a millionaire *beg*?")

# ================= GREG — 3:00
shot("Three P.M. Greg finally opens his door. And he calls you in.", scene="office", clock="3:00 PM", cast=[C("boss", 0.34, face="sad"), C("you", 0.66, facing=-1, face="nervous", from_x=0.95)], mood=("sad", 0.35))
face("boss", "sad", "office", bubbles=[B("boss", "Six months ago we lost our biggest client. I didn't tell anyone.")])
face("boss", "sad", "office", bubbles=[B("boss", "I've been paying your salaries out of my own savings.")])
face("you", "confused", "office", bubbles=[B("you", "Why didn't you tell anyone?")])
face("boss", "sad", "office", bubbles=[B("boss", "Because the moment you knew, you'd all start looking for new jobs. And I'd deserve it.")])
card("Sixty one thousand dollars. On all of you. The man everyone said was gambling.", "", {"kind": "number", "text": "-$61,000|SPENT ON YOU"})
face("boss", "sad", "office", bubbles=[B("boss", "Next month, there's nothing left.")])
face("you", "thinking", "office", "And then you remember a number. Three point two million. And a smiley face on a coffee cup.", mood=("hopeful", 0.4))

# ================= JO + GREG — 5:00
shot("Five P.M. Jo walks into your office, still wearing her apron.", scene="office", clock="5:00 PM", cast=[C("jo", 0.3, face="smirk", from_x=0.05), C("boss", 0.56, face="nervous"), C("you", 0.8, facing=-1, face="smile")])
face("jo", "smirk", "office", bubbles=[B("jo", "So. Pitch me.")])
card("Greg pitches for forty minutes. Jo asks four questions.", "*Forty* minutes", "gears")
face("jo", "smile", "office", "And right there in the room, her number drops by half a million dollars.", tag_to="$2,700,000", tag_at=2.4)
TAG["jo"] = "$2,700,000"
face("boss", "joy", "office", "And Greg's turns green.", tag_to="$439,000", tag_at=0.6, sfx=[(0.6, "cheer", -14)], mood=("triumph", 0.4))
TAG["boss"] = "$439,000"
shot("The whole office watches it happen. Nobody says the word gambling again.", scene="office", cast=[C("mike", 0.2, face="joy", pose="cheer"), C("dana", 0.4, face="joy", pose="cheer"), C("boss", 0.6, face="joy", pose="cheer"), C("you", 0.8, facing=-1, face="joy", pose="cheer")])
phone("Six P.M. Your phone buzzes. Riley.", "Riley", "We need to talk tonight. Don't be late.", set_="city", clock="6:00 PM", mood=("tension", 0.4))
face("you", "worried", "city", "We need to talk. The four scariest words in the English language.")
face("you", "nervous", "city", "You check your pocket. The ring is still there. Your number is still red. And you have no idea what she's going to say.")

# ================= WALT — 8:00
shot("Eight P.M. You go back to the park. Walt's still on the bench.", scene="city", set="cityNight", clock="8:00 PM", cast=[C("walt", 0.4, face="smile", pose="sit"), C("you", 0.68, facing=-1, face="neutral")], mood=("mystery", 0.35))
face("walt", "neutral", "city", set="cityNight", bubbles=[B("walt", "Twenty years ago, I got rich. Overnight.")])
face("walt", "sad", "city", set="cityNight", bubbles=[B("walt", "And I watched everyone I loved start looking at my money instead of me.")])
face("walt", "smile", "city", set="cityNight", bubbles=[B("walt", "Out here, people are honest with me. Even if they're honest that I'm nobody.")])
face("walt", "smirk", "city", set="cityNight", bubbles=[B("walt", "You gave me five dollars when you had less than nothing. That tells me more than any number.")])
face("walt", "neutral", "city", set="cityNight", bubbles=[B("walt", "Whoever you're worried about, kid? Ask them why they hid it. Not how much.")])
face("you", "thinking", "city", "And you finally understand why someone would hide a number.", set="cityNight")
paper("Riley.", "*Riley*.", sfx=[(0.0, "impact", -8)])
shot("You run home.", scene="city", set="cityNight", cast=[C("you", 0.6, from_x=-0.2, face="determined")], mood=("action", 0.4), sfx=[(0.1, "footstep", -10), (0.4, "footstep", -10), (0.7, "footstep", -10)])

# ================= 11:00 PM — the truth
shot("Eleven P.M. Riley's waiting on the couch. Her number's still there. So is yours.", scene="night", set="bedroomNight", clock="11:00 PM", cast=[C("riley", 0.38, face="worried"), C("you", 0.64, facing=-1, face="nervous", from_x=0.95)], mood=("tension", 0.35))
face("riley", "worried", "night", set="bedroomNight", bubbles=[B("riley", "Your number is red. Are you in trouble? Just tell me the truth.")])
face("you", "nervous", "night", "You'd planned it all. The dinner. The candles. The speech. None of that happened.", set="bedroomNight")
face("you", "worried", "night", "And you realize, if she's going to leave tonight, she should at least leave knowing the truth.", set="bedroomNight")
card("So you just take it out of your pocket.", "The *ring*", {"kind": "ring"})
face("riley", "shocked", "night", set="bedroomNight", bubbles=[B("riley", "That's why your number is red?")], camera="punch")
face("you", "smile", "night", set="bedroomNight", bubbles=[B("you", "It cost everything I had. And three thousand I didn't.")])
face("riley", "cry", "night", "And Riley starts crying. Not the way you'd hoped.", set="bedroomNight", mood=("sad", 0.35))
face("riley", "sad", "night", set="bedroomNight", bubbles=[B("riley", "My grandma left me that money. Two years before I met you.")])
face("riley", "sad", "night", set="bedroomNight", bubbles=[B("riley", "The last guy I dated found out. After that, every conversation was about it.")])
face("riley", "neutral", "night", set="bedroomNight", bubbles=[B("riley", "So I promised myself. I'd only marry someone who didn't know.")])
face("you", "surprised", "night", "And today, of all days, the whole world found out.", set="bedroomNight", camera="push")
face("riley", "smile", "night", set="bedroomNight", bubbles=[B("riley", "But you didn't know. You spent everything on a girl you thought was saving for a couch.")], mood=("hopeful", 0.4))
face("riley", "joy", "night", set="bedroomNight", bubbles=[B("riley", "Yes. Obviously, yes.")], mood=("triumph", 0.45))
shot("", scene="night", set="bedroomNight", cast=[C("riley", 0.42, face="joy", pose="cheer"), C("you", 0.6, facing=-1, face="joy", pose="cheer")], sfx=[(0.0, "cheer", -12)])
face("you", "happy", "night", "The happiest red number in the world.", set="bedroomNight")
shot("Across town, Greg is still staring at his green number, like it might disappear.", scene="office", cast=[C("boss", 0.5, face="joy")])
shot("Walt is still on his bench. With your five dollars folded in his pocket.", scene="city", set="cityNight", cast=[C("walt", 0.5, face="smile", pose="sit")])
shot("And tomorrow, Jo will draw a smiley face on a stranger's cup. Whatever number is floating over their head.", scene="city", cast=[C("jo", 0.5, face="happy", pose="wave")])

# ================= MIDNIGHT — cliffhanger
card("Midnight.", "", {"kind": "number", "text": "12:00|AM"}, sfx=[(0.2, "clock", -12)], mood=("mystery", 0.45))
shot("And every number disappears. Just like that.", scene="night", set="bedroomNight", cast=[C("riley", 0.42, face="happy", tag=None), C("you", 0.6, facing=-1, face="happy", tag=None)], sfx=[(0.3, "shimmer", -12)])
face("you", "smile", "night", "You laugh. Riley laughs. It's over.", set="bedroomNight", tag=None)
face("you", "shocked", "night", "Then a new number fades in above your head.", set="bedroomNight", tag="?", tag_to="18,262", tag_at=1.4, camera="punch", mood=("dark", 0.5), sfx=[(1.3, "glitch", -8)])
card("It's not money. There's no dollar sign. And it's going down.", "", {"kind": "number", "text": "18,262|AND FALLING"}, alarm=True)
face("riley", "smile", "night", "Riley's is smaller than yours. Much smaller.", set="bedroomNight", tag="9,140", camera="push", sfx=[(0.0, "stinger", -6)])
face("you", "scared", "night", "She hasn't noticed hers yet. She's still looking at the ring.", set="bedroomNight", tag="18,261", camera="push")
phone("Your phone lights up. Mike.", "Mike", "Dude. Is everyone's number going DOWN?", set_="bedroomNight")
paper("So what is it counting down to?", "What's it *counting*?", glitch=True)

# ================= CTA
paper("What number would you want to see above your own head? Tell me in the comments.", "Your *number*?", mood=("tension", 0.35))
shot("And subscribe. Because next time, we find out what it's counting.", scene="paper", end=dict(title="Counting *down*?"))

sb = {
  "title": "What if everyone could see your bank balance?",
  "res": "1920x1080", "fps": 30,
  "voice": {"engine": "elevenlabs", "voice_id": "Xb7hH8MSUJpSbSDYk0k2", "stability": 0.55, "style": 0.15,  # narrator: Alice
            "cast": {"m": ["TX3LPaxmHKxFdv7VOQHJ"], "f": ["cgSgspJ2msm6clMCkdW9"]},  # Liam (male), Jessica (female)
            "espeak_voice": "en-us+m3", "wpm": 180, "pitch": 30},
  "music": "auto", "pad": 0.15,
  "characters": {k: {"voice_type": v} for k, v in dict(you="m", riley="f", mike="m", boss="m", dana="f", jo="f", walt="m", suitman="m", grandma="f", kid="m", host="m").items()},
  "shots": S,
}
json.dump(sb, open("storyboard.json", "w"), indent=1)
# readable script
out = []
for s in S:
    if s["line"]: out.append(f"**NARRATOR:** {s['line']}")
    for b in s.get("bubbles", []): out.append(f"**{b['who'].upper()}:** \"{b['text']}\"")
open("/dev/null", "w").write("\n".join(out) + "\n")
words = sum(len(s["line"].split()) for s in S); spoken = sum(len(b["text"].split()) for s in S for b in s.get("bubbles", []))
print(len(S), "shots,", words, "narration words,", spoken, "character words, est", round((words + spoken) / 175, 1), "min")
