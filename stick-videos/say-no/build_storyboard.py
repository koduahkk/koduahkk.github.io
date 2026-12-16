"""Storyboard v2 for 'What If Nobody Could Say No for 24 Hours?' (Iffingo, ~8.5 min).

Written with domino-script, including the "heart" laws:
- the spine is the 7:59 no;
- you start the dominoes;
- public beats hit you;
- the 9 PM bomb ticks on screen;
- the Jenny/Riley mirror.
It also writes SCRIPT.md (the readable script) so the script and storyboard can't drift.
"""
import json
def C(who, x, **k): return dict(who=who, x=x, **k)
S = []
def shot(line, **k): S.append(dict(line=line, **k))
card = lambda line, heading, icon, **k: shot(line, scene="card", heading=heading, icon=icon, **k)
paper = lambda line, title, **k: shot(line, scene="paper", title=title, hide_title=True, **k)
def B(who, text, **k): return dict(who=who, text=text, speak=True, **k)
def face(who, f="neutral", scene="office", line="", **k):
    cu = dict(who=who, x=0.5, face=f)
    for key in ("facing", "label", "news", "earbuds"):
        if key in k: cu[key] = k.pop(key)
    shot(line, scene=scene, closeup=cu, **k)
def say(who, text, f="neutral", scene="office", **k): face(who, f, scene, "", bubbles=[B(who, text)], **k)
def phone(line, frm, text, set_="bedroom", **k): shot(line, scene="warm", set=set_, icon={"kind": "phone", "from": frm, "text": text}, bubbles=[B(frm.lower(), text)], **k)
H = []  # SCRIPT.md section headers, keyed by shot index
def sec(t): H.append((len(S), t))
N = "bedroomNight"

sec("7:59 AM — the last no")
shot("Monday, 7:59 AM. Riley asks if you'll come to her sister's wedding on Saturday.", scene="kitchen", clock="7:59 AM", cast=[C("riley", 0.36, face="smile", pose="explain"), C("you", 0.64, facing=-1, face="neutral", pose="phone")], mood=("calm", 0.35))
say("riley", "Please? It would mean a lot.", "smile", "kitchen")
say("you", "I can't. Work.", "neutral", "kitchen")
face("riley", "down", "kitchen", "It's the last time anyone on Earth says no for twenty-four hours.", camera="push", sfx=[(0.2, "stinger", -10)])

sec("8:00 AM — the keys")
shot("One minute later, your neighbour Dave knocks.", scene="warm", set="hallway", clock="8:00 AM", cast=[C("dave", 0.32, face="happy", pose="wave"), C("you", 0.66, facing=-1, face="neutral")], mood=("mystery", 0.4), sfx=[(0.3, "hit", -12)])
say("dave", "Hey. Can I borrow your car?", "happy", "warm", set="hallway")
face("you", "determined", "warm", "You open your mouth to say no. It says something else.", set="hallway", camera="push")
say("you", "Sure.", "afraid", "warm", set="hallway", camera="punch", sfx=[(0.0, "stinger", -8)])
shot("Your hand gives him the keys. You watch it happen, like it's someone else's hand.", scene="warm", set="hallway", cast=[C("dave", 0.36, face="joy", pose="reach"), C("you", 0.62, facing=-1, face="afraid", pose="reach")], props=[{"kind": "keys", "x": 0.49}])
paper("Starting now, nobody can refuse a request.", "Nobody can say *no*.", sfx=[(0.0, "impact", -8)])
card("Not with a word. Not with a head shake. Not by walking away. Ask anyone for anything, and their body does it. For the next twenty-four hours.", "For *24 hours*", {"kind": "xstamp", "text": "NO"})

sec("8:10 AM — the city")
shot("At first, it's funny. A kid asks the ice cream man for a free cone.", scene="street", clock="8:10 AM", cast=[C("icecream", 0.32, face="happy"), C("kid", 0.6, facing=-1, face="joy", pose="reach")], props=[{"kind": "icetruck", "x": 0.2}], mood=("playful", 0.4))
shot("By 8:20, every kid on the street has one, and the truck is empty.", scene="street", cast=[C("icecream", 0.22, face="afraid", pose="handsOnHead"), C("kid", 0.45, facing=-1, face="joy", pose="cheer"), C("kid2", 0.62, facing=-1, face="joy", pose="cheer"), C("kid3", 0.8, facing=-1, face="joy", pose="cheer")], props=[{"kind": "icetruck", "x": 0.1}])
shot("By nine, it isn't funny. A man walks into a bank and asks for all the money. The teller can't say no.", scene="city", clock="9:00 AM", cast=[C("robber", 0.35, face="smirk", pose="explain"), C("teller", 0.65, facing=-1, face="afraid", pose="holdFront")], mood=("tension", 0.4))
phone("Your phone buzzes. It's your bank.", "Your Bank", "Your account balance: $0.00", set_="hallway")
face("you", "afraid", "warm", "Your bank. Your savings. Gone in a duffel bag.", set="hallway", camera="punch", sfx=[(0.0, "stinger", -10)])
phone("You call the bank. A recording picks up.", "Your Bank", "Can you please hold?", set_="hallway")
face("you", "sweaty", "warm", "You hold. You can't hang up. Forty minutes of the same song, and your thumb never moves.", set="hallway", sfx=[(0.3, "tick", -14)])
card("Because the whole world runs on one tiny word.", "The world runs on *NO*", {"kind": "gears", "text": "NO"})
say("boss", "No, you can't have a raise.", "angry", "office")
say("waitress", "Sorry, we're closed.", "neutral", "kitchen")
say("bouncer", "No. You're not on the list.", "angry", "city")
paper("Take that word away, and people don't just get generous. They get robbed.", "Not generous. *Robbed*.")

sec("8:30 AM — your car")
face("you", "uneasy", "warm", "So now you need your car more than ever. You call Dave.", set="hallway", mood=("playful", 0.45))
say("you", "Can you bring it back?", "sweaty", "warm", set="hallway")
face("dave", "sweaty", "city", "He's already turning around. But at a red light, a teenager knocks on his window.")
say("teen", "Can I have your car?", "smirk", "city")
face("dave", "afraid", "city", "Dave hands it over. The kid is sixteen. He doesn't have a licence. He does have your car.")
card("By 9:30, your car has had five drivers. The last one is on the highway to Ohio.", "*Five* drivers", {"kind": "carmap", "n": 5})
shot("You walk to work. Three miles. And somewhere around mile two, you stop being scared.", scene="street", cast=[C("you", 0.6, from_x=-0.2, face="down")], sfx=[(0.1, "footstep", -12), (0.5, "footstep", -12), (0.9, "footstep", -12)])
face("you", "smirk", "street", "Because you realise it works both ways.", camera="push", sfx=[(0.2, "shimmer", -14)])

sec("11:00 AM — the raise")
shot("Eleven AM. Greg is waiting at your desk.", scene="office", clock="11:00 AM", cast=[C("boss", 0.34, face="angry", pose="crossArms"), C("you", 0.66, facing=-1, face="smirk", from_x=0.95)], mood=("playful", 0.45))
say("boss", "Where were you?", "angry", "office")
face("you", "smirk", "office", "Usually, you'd apologise. Today, you ask.", camera="push")
say("you", "Greg, can I have a raise?", "smirk", "office")
face("boss", "sweaty", "office", "Greg's face fights it. His mouth loses.", camera="push")
say("boss", "Yes. Double.", "afraid", "office", sfx=[(0.6, "counter", -12)])
shot("So you ask for more. A corner office. A company car, to replace the one in Ohio. Every Friday off. Greg says yes to all of it.", scene="office", cast=[C("you", 0.4, face="joy", pose="point"), C("boss", 0.62, facing=-1, face="sweaty", pose="holdFront")], sfx=[(0.8, "ding", -16), (1.8, "ding", -16), (2.8, "ding", -16)])
shot("Mike watches you do it. Then the whole office lines up at Greg's desk.", scene="office", cast=[C("boss", 0.16, face="afraid"), C("mike", 0.36, facing=-1, face="joy", pose="reach"), C("ben", 0.54, facing=-1, face="happy"), C("tasha", 0.7, facing=-1, face="happy"), C("you", 0.86, facing=-1, face="joy")])
face("dana", "neutral", "office", "Dana from accounting has sat next to Greg's office for eleven years. Every year, she asked for a promotion. Every year, Greg said no.", camera="push")
face("dana", "smirk", "office", "So Dana walks past the line and asks the only question that matters.", camera="push", mood=("tension", 0.4))
say("dana", "Greg, can I have the company?", "smirk", "office")
card("He signs it over on a napkin.", "On a *napkin*", {"kind": "napkin", "text": "THE COMPANY → DANA"}, sfx=[(0.6, "stinger", -10)])
face("boss", "afraid", "office", "Greg runs after her.")
say("boss", "Can I have it back?", "sweaty", "office")
shot("She can't say no either. She hands it back. So she asks again. He hands it over. Four times.", scene="office", cast=[C("dana", 0.4, face="angry", pose="reach"), C("boss", 0.6, facing=-1, face="sweaty", pose="reach")], props=[{"kind": "napkin", "x": 0.5, "flip": True}])
face("dana", "thinking", "office", "Then Dana gets smart.")
say("dana", "Greg, can you never ask me for anything again?", "smirk", "office")
say("boss", "…Yes.", "down", "office")
paper("And that's the end of Greg.", "The end of *Greg*.", sfx=[(0.0, "impact", -10)])
shot("Dana climbs onto a desk. She learned the trick by watching you.", scene="office", cast=[C("dana", 0.5, face="smirk", pose="explain", y=0.71), C("mike", 0.22, face="uneasy"), C("you", 0.8, facing=-1, face="uneasy")], props=[{"kind": "desk", "x": 0.5}], mood=("dark", 0.4))
say("dana", "Can everyone give back what they asked for?", "smirk", "office")
face("you", "down", "office", "Your raise. Your office. Your Fridays. Gone.")
say("dana", "And can you all work every night this week? Starting tonight. Nine o'clock.", "smirk", "office")
shot("Forty people say yes. Including you.", scene="office", cast=[C("mike", 0.2, face="down"), C("ben", 0.4, face="down"), C("tasha", 0.6, face="down"), C("you", 0.8, facing=-1, face="down")])
card("Nine o'clock. Tonight. Your body is already on the schedule.", "", {"kind": "number", "text": "9:00|TONIGHT"}, alarm=True, sfx=[(0.2, "clock", -10)])

sec("1:00 PM — the screen")
shot("One PM. The office TV is on. That's how the world finds out it works through a screen.", scene="office", clock="1:00 PM", cast=[C("mike", 0.25, face="surprised"), C("you", 0.45, face="surprised"), C("dana", 0.65, face="surprised")], props=[{"kind": "tv", "x": 0.85}], mood=("mystery", 0.45))
face("tvman", "smirk", "city", "A man on Channel 9 leans into the camera.", label="Channel 9 news", news="LIVE: ASK ANYTHING", camera="push")
say("tvman", "If you can hear me, send me one dollar.", "smirk", "city", label="Channel 9 news", news="LIVE: ASK ANYTHING")
face("you", "afraid", "office", "Forty million people do. Including you. With your last dollar. By 1:05, he's a billionaire.", sfx=[(0.4, "counter", -10)])
shot("By two, people figure out phones work too. Your phone rings. A stranger.", scene="office", cast=[C("you", 0.5, face="uneasy", pose="phone")], sfx=[(0.2, "phonering", -12)])
say("stranger", "Can you read me your bank password?", "smirk", "city")
face("you", "smirk", "office", "You read it to him. There's nothing left in there. For the first time today, being broke saves you.")
face("tvman", "joy", "city", "At 1:20, he asks for a house. Eleven people mail him their keys.", label="Channel 9 news", news="LIVE: ASK ANYTHING")
face("president", "determined", "city", "So at three, the President goes on air. One sentence.", label="Presidential news", news="ADDRESS TO THE NATION", clock="3:00 PM", mood=("tension", 0.45))
say("president", "Please turn off your TV, and don't turn it back on until tomorrow.", "determined", "city", label="Presidential news", news="ADDRESS TO THE NATION")
shot("Three hundred million screens go black. Which means nobody can warn anyone about what happens next.", scene="office", cast=[C("mike", 0.25, face="uneasy"), C("you", 0.45, face="uneasy")], props=[{"kind": "tv", "x": 0.85, "off": True}], sfx=[(0.3, "glitch", -10)], mood=("dark", 0.4))

sec("4:00 PM — first one wins")
shot("Four PM. Mike runs back into the office. He's pale.", scene="office", clock="4:00 PM", cast=[C("mike", 0.4, face="afraid", from_x=0.05), C("you", 0.7, facing=-1, face="surprised")])
say("mike", "A guy on the street asked for my wallet. Then my house keys.", "afraid", "office")
shot("You go with him. You find the guy two blocks away, still in an orange jumpsuit. At ten, someone asked a prison guard to open the doors. He did.", scene="street", cast=[C("convict", 0.25, face="smirk"), C("mike", 0.6, facing=-1, face="angry"), C("you", 0.78, facing=-1, face="determined")], mood=("tension", 0.5))
face("you", "determined", "street", "You open your mouth to ask. He's faster.", camera="push")
say("convict", "Can I have your wallet too?", "smirk", "street", camera="punch", sfx=[(0.0, "stinger", -8)])
face("you", "afraid", "street", "Your hand is already holding it out. That's when you learn the most important rule of the day.")
face("convict", "smirk", "street", "His whole plan was just to talk first.")
card("Whoever asks first, wins.", "First *ask* wins", {"kind": "text", "text": "1ST"})
shot("By five, the whole city knows. People walk with their hands over their mouths.", scene="city", clock="5:00 PM", cast=[C("ben", 0.25, face="afraid", pose="facepalm"), C("tasha", 0.5, facing=-1, face="afraid", pose="facepalm"), C("waitress", 0.75, face="afraid", pose="facepalm")])
shot("Strangers start shouting requests at each other across the street, like a duel.", scene="city", cast=[C("ben", 0.25, face="angry", pose="point"), C("teen", 0.75, facing=-1, face="angry", pose="point")], bubbles=[B("ben", "Can you leave me alone?"), B("teen", "Can YOU leave ME alone?")])
face("mike", "determined", "city", "Then Mike shoves his earbuds in and turns the music all the way up. If you can't hear the question, it can't touch you.", earbuds=True)
shot("Every electronics store in the city sells out in eleven minutes. Mostly because people ask the cashier if they can have them for free.", scene="city", cast=[C("teller", 0.3, face="sweaty", pose="holdFront"), C("kid", 0.55, facing=-1, face="joy", pose="reach"), C("lady", 0.75, facing=-1, face="joy", pose="reach")])
face("you", "smirk", "city", "Mike gives you his spare pair. So you find the man in the jumpsuit again. Earbuds in. You walk up behind him and pull one out.", earbuds=True, mood=("triumph", 0.4))
say("you", "Can we have everything back?", "smirk", "city", earbuds=True)
shot("He empties his pockets onto the sidewalk. Mike's wallet. Mike's keys. Yours. And forty more.", scene="city", cast=[C("convict", 0.4, face="afraid", pose="holdFront"), C("you", 0.66, facing=-1, face="joy")], props=[{"kind": "wallets", "x": 0.52}], sfx=[(0.5, "counter", -12)])

sec("6:30 PM — Jenny")
shot("On the way home, you pass a man on his knees outside an apartment, shouting up at a window.", scene="street", set="cityNight", clock="6:30 PM", cast=[C("romeo", 0.4, face="sad", pose="kneel"), C("you", 0.8, facing=-1, face="uneasy")], mood=("sad", 0.4))
say("romeo", "Jenny! Can you take me back?", "sad", "city", set="cityNight")
shot("A door opens. Jenny comes down the stairs, crying, and gets in his car. She doesn't want to. She can't say no.", scene="street", set="cityNight", cast=[C("jenny", 0.3, face="weep", from_x=0.05), C("romeo", 0.55, face="smirk"), C("you", 0.85, facing=-1, face="afraid")])
face("you", "afraid", "city", "You run the rest of the way home.", set="cityNight", camera="push", sfx=[(0.1, "footstep", -12), (0.4, "footstep", -12), (0.7, "footstep", -12)])

sec("8:30 PM — home")
shot("You get home. Earbuds in. Door locked. Riley gently takes one earbud out.", scene="night", set=N, clock="8:30 PM", cast=[C("riley", 0.38, face="smile", pose="reach"), C("you", 0.6, facing=-1, face="surprised")], mood=("calm", 0.35))
shot("Riley heard about the rule at work. She hasn't asked you for anything all day. She was waiting for you to get home.", scene="night", set=N, cast=[C("riley", 0.4, face="smile", pose="crossArms"), C("you", 0.62, facing=-1, face="uneasy")])
say("riley", "Will you look at me? Not your phone. Me.", "smile", "night", set=N)
face("riley", "smile", "night", "You look. Usually, Riley lets things go. Today, she has questions she's been saving for five years.", set=N, camera="push", mood=("hopeful", 0.35))
say("riley", "Will you come to my sister's wedding?", "smile", "night", set=N, clock="8:41 PM")
face("you", "neutral", "night", "This morning, you said no. Now you can't.", set=N)
say("you", "Yes.", "smile", "night", set=N)
face("you", "happy", "night", "And the strange part? You're glad.", set=N)
say("riley", "Will you dance with me?", "smile", "night", set=N, clock="8:44 PM")
shot("You haven't danced since your wedding. In the kitchen, with no music, you dance.", scene="night", set=N, cast=[C("riley", 0.44, face="joy", pose="reach"), C("you", 0.56, facing=-1, face="joy", pose="reach")], mood=("hopeful", 0.4))
say("riley", "Will you put your phone in the drawer tonight? Just us?", "smile", "night", set=N, clock="8:47 PM")
say("you", "Yes.", "happy", "night", set=N)
shot("She's smiling. You're smiling. The clock on the oven says 8:52.", scene="night", set=N, clock="8:52 PM", cast=[C("riley", 0.42, face="joy"), C("you", 0.6, facing=-1, face="joy")], mood=("hopeful", 0.45))
card("Across town, Dana's nine o'clock is waiting.", "", {"kind": "number", "text": "8:58|PM"}, alarm=True, sfx=[(0.2, "clock", -10)], mood=("dark", 0.45))
say("riley", "Will you choose me? Just once?", "smile", "night", set=N, clock="8:59 PM", clockRed=True, camera="push")
face("you", "happy", "night", "You open your mouth to say yes. Then the clock hits nine.", set=N, clock="9:00 PM", clockRed=True, sfx=[(2.4, "stinger", -8)])
shot("Your legs stand up on their own. Your hand takes the phone back out of the drawer. Your other hand grabs your coat.", scene="night", set=N, clock="9:00 PM", clockRed=True, cast=[C("riley", 0.3, face="surprised"), C("you", 0.62, face="afraid", pose="reach")])
say("riley", "Where are you going? Will you stay?", "uneasy", "night", set=N, camera="push")
face("you", "afraid", "night", "Your body stops in the doorway. Two requests. One body. But Dana asked first.", set=N, camera="push")
shot("Your legs carry you out the door. Riley watches you choose your boss over her. Again.", scene="night", set=N, cast=[C("riley", 0.3, face="down"), C("you", 0.9, from_x=0.6, face="afraid")], mood=("sad", 0.45))

sec("9:30 PM — the mirror")
shot("You're halfway down the street when Riley's phone rings. You can hear it through the open window.", scene="city", set="cityNight", cast=[C("you", 0.6, face="afraid", from_x=0.3)], sfx=[(0.4, "phonering", -12)])
phone("It's Marcus. Her ex.", "Marcus", "Riley. Can you come over?", set_=N)
shot("You hear the front door open behind you. You can't turn around. Neither can she.", scene="city", set="cityNight", cast=[C("riley", 0.18, face="weep", from_x=0.05), C("you", 0.85, facing=1, face="weep", from_x=0.6)], camera="static", mood=("dark", 0.5))

sec("8:00 AM — it ends")
shot("At 9:14, you walk into the office. Forty people at their desks. Nobody looks at anybody.", scene="office", set="officeNight", clock="9:14 PM", cast=[C("mike", 0.25, face="down"), C("ben", 0.45, face="down"), C("you", 0.7, facing=-1, face="down", from_x=0.95)], mood=("sad", 0.35))
shot("You work all night. At midnight, Dana asks for coffee. At two, a report. At four, the whole archive, re-filed by hand. Mike falls asleep standing up. Dana asks him to wake up. He does.", scene="office", set="officeNight", cast=[C("dana", 0.3, face="smirk", pose="point"), C("you", 0.66, facing=-1, face="sleepy", pose="holdFront")], props=[{"kind": "papers", "x": 0.66}], mood=("sad", 0.35))
card("And at 8 AM, it ends. All over the city, people try the word they've missed for a whole day.", "The first *no*", {"kind": "crowd", "say": "NO!"}, clock="8:00 AM", sfx=[(0.2, "clock", -10)], mood=("mystery", 0.4))
shot("At 8:05, Dave knocks on your door.", scene="warm", set="hallway", cast=[C("dave", 0.32, face="smile", pose="wave"), C("you", 0.66, facing=-1, face="angry")], sfx=[(0.3, "hit", -12)])
say("dave", "Hey, can I borrow your—", "smile", "warm", set="hallway")
say("you", "No.", "angry", "warm", set="hallway", camera="punch", sfx=[(0.0, "impact", -10)])
face("dave", "sweaty", "warm", "It doesn't matter. Your car is still in Ohio.", set="hallway")
say("teller", "No!", "angry", "city")
say("cop", "Absolutely not.", "angry", "street")
face("boss", "joy", "office", "Greg sits alone in an empty office, saying no to nothing in particular, over and over. It's the happiest he's been in years.")
shot("You run home. Riley's at the kitchen table, still in yesterday's clothes. She doesn't say where she went. You don't ask. You're scared of the answer.", scene="kitchen", cast=[C("riley", 0.4, face="down", pose="sit"), C("you", 0.72, facing=-1, face="sweaty", from_x=0.95)], props=[{"kind": "dinner_table", "x": 0.45}], mood=("sad", 0.45))
shot("Your phone buzzes. Dana.", scene="warm", set="kitchen", icon={"kind": "phone", "from": "Dana", "text": "Can you stay late tonight?"})
say("dana", "Can you stay late tonight?", "smirk", "office")
face("riley", "sad", "kitchen", "Riley looks up. Yesterday at 7:59, you said no to her. Now you can say it to anyone. One word.", camera="push")
face("you", "sad", "kitchen", "You say yes.", camera="punch", sfx=[(0.0, "impact", -8)])

shot("Who's the one person you can't say no to? Tell me in the comments. And subscribe.", scene="paper", end=dict(title="Can you say *no*?"), mood=("calm", 0.3))

sb = {
  "title": "What If Nobody Could Say No for 24 Hours?",
  "res": "1920x1080", "fps": 30,
  "voice": {"engine": "elevenlabs", "voice_id": "Xb7hH8MSUJpSbSDYk0k2", "stability": 0.55, "style": 0.15,
            "cast": {"m": ["TX3LPaxmHKxFdv7VOQHJ"], "f": ["cgSgspJ2msm6clMCkdW9"]},
            "espeak_voice": "en-us+m3", "wpm": 180, "pitch": 30},
  "music": "auto", "pad": 0.15,
  "characters": {k: {"voice_type": v} for k, v in dict(you="m", riley="f", dave="m", boss="m", dana="f", mike="m", tvman="m", president="m", convict="m", teen="m",
                  waitress="f", bouncer="m", teller="f", cop="m", romeo="m", jenny="f", marcus="m", stranger="m", **{"your bank": "f"}).items()},
  "shots": S,
}
json.dump(sb, open("storyboard.json", "w"), indent=1)
# readable script, generated from the storyboard
hd = dict(H); out = ["# What If Nobody Could Say No for 24 Hours? (v2)",
  "Iffingo · ~8.5 min · 1080p light mode · narrator Alice, men Liam, women Jessica · written with `domino-script` (with the heart laws)", "",
  "**Spine:** at 7:59 you say no to Riley. It's the last no on Earth, and the ending pays it off.",
  "**Bomb:** Dana's 9 o'clock, ticking on screen 8:41 → 8:52 → 8:58 → 8:59.",
  "**Mirror:** Jenny is made to take her ex back. Then Marcus calls Riley.", "", "---", ""]
for i, s in enumerate(S):
    if i in hd: out += ["", f"### {hd[i]}"]
    if s["scene"] == "card": out.append(f"*(Card: {s.get('heading') or s['icon'].get('text', '')})*")
    if s["line"]: out.append(f"**NARRATOR:** {s['line']}")
    for b in s.get("bubbles", []): out.append(f"**{b['who'].upper()}:** \"{b['text']}\"")
open("SCRIPT.md", "w").write("\n".join(out) + "\n")
words = sum(len(s["line"].split()) for s in S); spoken = sum(len(b["text"].split()) for s in S for b in s.get("bubbles", []))
cards = sum(1 for s in S if s["scene"] == "card")
print(len(S), "shots,", cards, "cards,", words, "narration words,", spoken, "character words, est", round((words + spoken) / 170, 1), "min")
