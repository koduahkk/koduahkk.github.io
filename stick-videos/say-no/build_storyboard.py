"""Storyboard for 'What If Nobody Could Say No for 24 Hours?' (Iffingo, ~8.5 min).

Written with the domino-script skill: every line is caused by the one before. Narration matches SCRIPT.md word for word.
Extra fields read only by the aiTrends bridge (tools/build_shots.py): set, sfx, mood, glitch, alarm.
"""
import json
def C(who, x, **k): return dict(who=who, x=x, **k)
S = []
def shot(line, **k): S.append(dict(line=line, **k))
card = lambda line, heading, icon, **k: shot(line, scene="card", heading=heading, icon=icon, **k)
paper = lambda line, title, **k: shot(line, scene="paper", title=title, hide_title=True, **k)
def phone(line, frm, text, set_="bedroom", **k): shot(line, scene="warm", set=set_, icon={"kind": "phone", "from": frm, "text": text}, bubbles=[B(frm.lower(), text)], **k)
def B(who, text, **k): return dict(who=who, text=text, speak=True, **k)
def face(who, f="neutral", scene="office", line="", **k):
    cu = dict(who=who, x=0.5, face=f)
    for key in ("facing", "label", "news"):
        if key in k: cu[key] = k.pop(key)
    shot(line, scene=scene, closeup=cu, **k)
def say(who, text, f="neutral", scene="office", **k): face(who, f, scene, "", bubbles=[B(who, text)], **k)

# ================= 8:00 AM — the keys
shot("Monday, 8 AM. Your neighbour Dave knocks on your door.", scene="warm", set="hallway", clock="8:00 AM", cast=[C("dave", 0.32, face="happy", pose="wave"), C("you", 0.66, facing=-1, face="sleepy")], mood=("mystery", 0.4), sfx=[(0.3, "hit", -10)])
say("dave", "Hey. Can I borrow your car?", "happy", "warm", set="hallway")
face("you", "determined", "warm", "You open your mouth to say no. It says something else.", set="hallway", camera="push")
say("you", "Sure.", "scared", "warm", set="hallway", camera="punch", sfx=[(0.0, "stinger", -8)])
shot("Your hand gives him the keys. You watch it happen, like it's someone else's hand.", scene="warm", set="hallway", cast=[C("dave", 0.36, face="joy", pose="reach"), C("you", 0.62, facing=-1, face="scared", pose="reach")], props=[{"kind": "keys", "x": 0.49}])
paper("Starting this morning, nobody on Earth can say no.", "Nobody can say *no*.", sfx=[(0.0, "impact", -8)])
card("Not the word. Not a head shake. Not walking away. Ask anyone for anything, and their body does it.", "Not the *word*", {"kind": "xstamp", "text": "NO"})
card("For the next twenty-four hours.", "", {"kind": "number", "text": "24|HOURS"})

# ================= 8:10 AM — the city
shot("At first, it's funny. A kid asks the ice cream man for a free cone.", scene="street", clock="8:10 AM", cast=[C("icecream", 0.32, face="happy"), C("kid", 0.6, facing=-1, face="joy", pose="reach")], props=[{"kind": "icetruck", "x": 0.2}], mood=("playful", 0.4))
shot("So does every kid on the street. By 8:20, the truck is empty.", scene="street", cast=[C("icecream", 0.22, face="shocked", pose="handsOnHead"), C("kid", 0.45, facing=-1, face="joy", pose="cheer"), C("kid2", 0.62, facing=-1, face="joy", pose="cheer"), C("kid3", 0.8, facing=-1, face="joy", pose="cheer")], props=[{"kind": "icetruck", "x": 0.1}])
card("But by 9, a bank is empty too. A man walks in and asks for all the money. The teller can't say no.", "The *bank*", {"kind": "bank"}, mood=("tension", 0.4))
card("Traffic stops working next. Every driver asks to cut in. Every other driver lets them. By 8:45, the main bridge is a parking lot.", "*Gridlock*", {"kind": "traffic"})
shot("The police catch him in ten minutes. He asks them to let him go. They hold the door.", scene="street", cast=[C("cop", 0.3, face="sweaty", pose="explain"), C("robber", 0.66, facing=-1, face="smirk", pose="wave", from_x=0.3)])
card("Because the whole world runs on one tiny word.", "The world runs on *NO*", {"kind": "gears", "text": "NO"})
say("boss", "No, you can't have a raise.", "angry", "office")
say("waitress", "Sorry, we're closed.", "neutral", "kitchen")
say("bouncer", "No. You're not on the list.", "angry", "city")
paper("Take that word away, and people don't just get generous. They get robbed.", "Not generous. *Robbed*.")

# ================= 8:15 AM — your car
face("you", "worried", "warm", "You need your car. So you call Dave.", set="hallway", clock="8:15 AM", mood=("playful", 0.45))
say("you", "Can you bring it back?", "sweaty", "warm", set="hallway")
face("dave", "sweaty", "city", "He can't say no. He's already turning around. But at a red light, a teenager knocks on his window.")
say("teen", "Can I have your car?", "smirk", "city")
card("Dave gets out. The teenager drives off. At a gas station, a woman asks the teenager for it. Then a man asks her.", "*Five* drivers", {"kind": "carmap", "n": 5})
card("By 9:30, your car has had five drivers. The last one is on the highway to Ohio.", "", {"kind": "number", "text": "OHIO|YOUR CAR IS IN"})
shot("So you take the bus. Usually, the driver ignores everyone.", scene="street", cast=[C("you", 0.55, face="down", pose="stand")], props=[{"kind": "busstop", "x": 0.3}])
card("Today, every passenger asks for a different stop. He says yes to all of them.", "Every *stop*", {"kind": "bus"})
shot("The bus drives in circles for an hour. You walk the last two miles.", scene="street", cast=[C("you", 0.6, from_x=-0.2, face="down")], sfx=[(0.1, "footstep", -12), (0.5, "footstep", -12), (0.9, "footstep", -12)])

# ================= 10:00 AM — the country
card("By ten, someone asks a prison guard to open the doors. By eleven, every prison in the country is empty.", "*Empty* prisons", {"kind": "prison"}, clock="10:00 AM", mood=("tension", 0.45))
card("Airports are worse. A passenger asks the pilot to go to Hawaii. So the flight to Chicago lands in Honolulu.", "Next stop: *Hawaii*", {"kind": "plane", "text": "HONOLULU"})
card("Then it takes off again, because someone else asked for Paris.", "", {"kind": "plane", "text": "PARIS"})
card("Restaurants close by half past ten. Every customer asks for their meal on the house.", "On the *house*", {"kind": "xstamp", "text": "CLOSED"})

# ================= 11:00 AM — the raise
shot("Eleven AM. You walk into work, three hours late. Greg is waiting at your desk.", scene="office", clock="11:00 AM", cast=[C("boss", 0.34, face="angry", pose="crossArms"), C("you", 0.66, facing=-1, face="sweaty", from_x=0.95)], mood=("playful", 0.4))
say("boss", "Where were you?", "angry", "office")
face("you", "smirk", "office", "Usually, you'd apologise. Today, you get an idea.", camera="push")
say("you", "Greg… can I have a raise?", "smirk", "office")
face("boss", "sweaty", "office", "Greg's face fights it. His mouth loses.", camera="push")
say("boss", "Yes. Double.", "shocked", "office", sfx=[(0.6, "counter", -12)])
shot("Mike heard that. Mike asks for triple. Then the whole office lines up at Greg's desk.", scene="office", cast=[C("boss", 0.16, face="afraid"), C("mike", 0.36, facing=-1, face="joy", pose="reach"), C("ben", 0.54, facing=-1, face="happy"), C("tasha", 0.7, facing=-1, face="happy"), C("you", 0.86, facing=-1, face="joy")])
face("dana", "smirk", "office", "Then Dana from accounting walks past the line and asks the only question that matters.", camera="push", mood=("tension", 0.4))
say("dana", "Greg, can I have the company?", "smirk", "office")
card("He signs it over on a napkin.", "On a *napkin*", {"kind": "napkin", "text": "THE COMPANY → DANA"}, sfx=[(0.6, "stinger", -10)])
face("boss", "afraid", "office", "Greg runs after her.")
say("boss", "Can I have it back?", "sweaty", "office")
shot("She can't say no either. She hands him the napkin. So she asks for it again. He hands it back. Four times.", scene="office", cast=[C("dana", 0.4, face="angry", pose="reach"), C("boss", 0.6, facing=-1, face="sweaty", pose="reach")], props=[{"kind": "napkin", "x": 0.5, "flip": True}])
face("dana", "thinking", "office", "Then Dana gets smart.")
say("dana", "Greg, can you never ask me for anything again?", "smirk", "office")
say("boss", "…Yes.", "down", "office")
paper("And that's the end of Greg.", "The end of *Greg*.", sfx=[(0.0, "impact", -10)])
shot("Dana climbs onto a desk. She's the boss now. And she's figured it out faster than anyone.", scene="office", cast=[C("dana", 0.5, face="smirk", pose="explain", y=0.71), C("mike", 0.22, face="worried"), C("you", 0.8, facing=-1, face="worried")], props=[{"kind": "desk", "x": 0.5}], mood=("dark", 0.4))
say("dana", "Can everyone give their raises back?", "smirk", "office")
shot("Forty people say yes. Including you.", scene="office", cast=[C("mike", 0.2, face="down"), C("ben", 0.4, face="down"), C("tasha", 0.6, face="down"), C("you", 0.8, facing=-1, face="down")])
say("dana", "And can you all work every night this week? Starting tonight. Nine o'clock.", "smirk", "office")
face("you", "afraid", "office", "Forty people say yes again.", camera="punch", sfx=[(0.0, "stinger", -10)])
shot("By noon, Greg is sweeping the floor. Dana has his office. And your nights belong to the woman who used to borrow your stapler.", scene="office", clock="12:00 PM", cast=[C("boss", 0.3, face="down", pose="holdFront"), C("dana", 0.7, facing=-1, face="smirk", pose="crossArms")], props=[{"kind": "broom", "x": 0.34}])

# ================= 1:00 PM — the screen
shot("One PM. The whole office is watching the news. That's how the world finds out it works through a screen.", scene="office", clock="1:00 PM", cast=[C("mike", 0.25, face="surprised"), C("you", 0.45, face="surprised"), C("dana", 0.65, face="surprised")], props=[{"kind": "tv", "x": 0.85}], mood=("mystery", 0.45))
face("tvman", "smirk", "city", "A man on Channel 9 leans into the camera.", label="Channel 9 news", news="LIVE: ASK ANYTHING", camera="push")
say("tvman", "If you can hear me, send me one dollar.", "smirk", "city", label="Channel 9 news", news="LIVE: ASK ANYTHING")
card("Forty million phones open at once. Including yours. By 1:05, he's a billionaire.", "", {"kind": "number", "text": "$40,000,000|IN FIVE MINUTES"}, sfx=[(0.4, "counter", -10)])
card("A pizza chain sees it and asks everyone watching to order a large. By two, the country is out of cheese.", "Out of *cheese*", {"kind": "pizza"})
card("Then every channel wants a piece. Buy this. Vote for me. Quit your job. People who were watching cartoons are selling their houses.", "Every *channel*", {"kind": "tv", "text": "QUIT YOUR JOB"}, alarm=True)
face("president", "determined", "city", "So at three, the President goes on air. One sentence.", label="Presidential news", news="ADDRESS TO THE NATION", clock="3:00 PM", mood=("tension", 0.45))
say("president", "Please turn off your TV, and don't turn it back on until tomorrow.", "determined", "city", label="Presidential news", news="ADDRESS TO THE NATION")
card("Three hundred million screens go black. It's the best request anyone makes all day.", "", {"kind": "tv", "off": True}, sfx=[(0.6, "glitch", -10)])
paper("It also means nobody can warn anyone about what happens next.", "Nobody can *warn* you.", mood=("dark", 0.4))

# ================= 4:00 PM — first one wins
shot("Four PM. Mike runs back into the office. He's pale.", scene="office", clock="4:00 PM", cast=[C("mike", 0.4, face="afraid", from_x=0.05), C("you", 0.7, facing=-1, face="surprised")])
say("mike", "A guy on the street asked for my wallet. Then my house keys.", "afraid", "office")
shot("So you go with him to get them back. You find the guy two blocks away, in a long coat.", scene="street", cast=[C("stranger", 0.25, face="smirk"), C("mike", 0.6, facing=-1, face="angry"), C("you", 0.78, facing=-1, face="determined")], mood=("tension", 0.5))
face("you", "determined", "street", "You open your mouth to ask. He's faster.", camera="push")
say("stranger", "Can I have your wallet too?", "smirk", "street", camera="punch", sfx=[(0.0, "stinger", -8)])
face("you", "afraid", "street", "Your hand is already holding it out. That's when you learn the most important rule of the day.")
card("Whoever asks first, wins.", "First *ask* wins", {"kind": "text", "text": "1ST"})
shot("By five, the whole city knows it. Strangers shout requests across the street.", scene="city", clock="5:00 PM", cast=[C("teen", 0.25, face="angry", pose="point"), C("teller", 0.55, face="afraid"), C("cop", 0.8, facing=-1, face="angry", pose="point")])
shot("People walk with their hands over their mouths. Nobody makes eye contact.", scene="city", cast=[C("ben", 0.25, face="afraid", pose="facepalm"), C("tasha", 0.5, facing=-1, face="afraid", pose="facepalm"), C("waitress", 0.75, face="afraid", pose="facepalm")])
face("mike", "determined", "city", "Then Mike shoves his earbuds in and turns the music all the way up. Because if you can't hear the question, it can't touch you.", earbuds=True)
card("It works. By six, everyone in the city has music blasting in their ears. It's the quietest rush hour in history.", "The quietest *rush hour*", {"kind": "earbuds"}, mood=("calm", 0.4))
face("you", "smirk", "city", "Which gives you an idea. You find the stranger again. He's got earbuds in too. You walk up behind him and pull one out.")
say("you", "Can we have everything back?", "smirk", "city")
shot("He empties his pockets onto the sidewalk. Mike's wallet. Mike's keys. Yours. And forty other wallets.", scene="city", cast=[C("stranger", 0.4, face="afraid", pose="holdFront"), C("you", 0.66, facing=-1, face="joy")], props=[{"kind": "wallets", "x": 0.52}], sfx=[(0.5, "counter", -12)])
shot("Mike runs home with his keys. Ten minutes later, he calls you.", scene="city", cast=[C("mike", 0.5, from_x=0.1, face="joy")])
phone("", "Mike", "There's a family in my living room.", set_="city")
card("At noon, they knocked and asked to move in. His roommate said yes. They've already painted the kitchen.", "New *roommates*", {"kind": "house"})
shot("You walk home with your music up and your wallet back. For the first time all day, you're winning.", scene="city", cast=[C("you", 0.55, from_x=0.1, face="joy")], mood=("triumph", 0.4))

# ================= 8:00 PM — twelve hours left
card("Eight PM. Twelve hours left. The banks are empty. The prisons are empty.", "", {"kind": "number", "text": "12|HOURS LEFT"}, clock="8:00 PM", mood=("dark", 0.4), sfx=[(0.2, "clock", -12)])
face("tvman", "afraid", "city", "And the billionaire from Channel 9 is broke again. Because at seven, someone knocked on his door and asked for the money back.", set="cityNight")
card("So people start asking for the big things. A man on a rooftop asks the whole street for their shoes. A woman asks her ex to take her back.", "The *big* things", {"kind": "crowd", "color": "#e0475b"})
card("By nine, someone has asked the mayor for the city.", "The *city*", {"kind": "globe"})
card("He signs it over. On a napkin.", "", {"kind": "napkin", "text": "THE CITY → ???"})

# ================= 9:00 PM — home
shot("You get home. Earbuds in. Door locked. At least here, nobody can ask you for anything.", scene="night", set="bedroomNight", clock="9:00 PM", cast=[C("you", 0.5, face="happy")], mood=("calm", 0.35))
shot("Riley gently takes one earbud out.", scene="night", set="bedroomNight", cast=[C("riley", 0.38, face="smile", pose="reach"), C("you", 0.6, facing=-1, face="surprised")])
face("riley", "smile", "night", "Usually, Riley lets things go. Today, she has five years of questions saved up.", set="bedroomNight", camera="push", mood=("hopeful", 0.35))
say("riley", "Will you come to my sister's wedding?", "smile", "night", set="bedroomNight")
face("you", "neutral", "night", "You've said no for six months. Not tonight.", set="bedroomNight")
say("you", "Yes.", "smile", "night", set="bedroomNight")
face("riley", "joy", "night", "She smiles. So she tries a bigger one.", set="bedroomNight")
say("riley", "Will you stop working weekends? For us?", "smile", "night", set="bedroomNight")
say("you", "Yes.", "happy", "night", set="bedroomNight")
shot("And for one second, it's the best night of your relationship.", scene="night", set="bedroomNight", cast=[C("riley", 0.42, face="joy"), C("you", 0.6, facing=-1, face="joy")], mood=("hopeful", 0.45))
card("Then the clock hits nine. Your legs stand up on their own. Your hand grabs your coat.", "", {"kind": "number", "text": "9:00|PM"}, alarm=True, mood=("dark", 0.45), sfx=[(0.2, "clock", -10)])
say("riley", "Where are you going? Will you stay?", "uneasy", "night", set="bedroomNight", camera="push")
face("you", "afraid", "night", "Your body stops in the doorway. Two requests. One body. But Dana asked first.", set="bedroomNight", camera="push")
shot("Your legs carry you out the door. Riley watches you choose your boss over her. Again.", scene="night", set="bedroomNight", cast=[C("riley", 0.3, face="down"), C("you", 0.9, from_x=0.6, face="afraid")], mood=("sad", 0.4))

# ================= 8:00 AM — it ends
shot("You work all night. At midnight, Dana asks for coffee. At two, a report. At four, she asks you to re-file the whole archive by hand. You say yes every time.", scene="office", set="officeNight", cast=[C("dana", 0.3, face="smirk", pose="point"), C("you", 0.66, facing=-1, face="sleepy", pose="holdFront")], props=[{"kind": "papers", "x": 0.66}])
card("And at 8 AM, it ends.", "", {"kind": "number", "text": "8:00|AM"}, clock="8:00 AM", sfx=[(0.2, "clock", -10)], mood=("mystery", 0.4))
card("All over the city, people try the word they've missed for a whole day. The bank teller. The police. Dave.", "The first *no*", {"kind": "crowd", "say": "NO!"})
say("dave", "No.", "angry", "city")
say("teller", "No!", "angry", "city")
say("cop", "Absolutely not.", "angry", "street")
shot("You can say no again. So you run home. Riley's at the kitchen table, still in yesterday's clothes. She doesn't ask you anything. She's done asking.", scene="kitchen", cast=[C("riley", 0.4, face="down", pose="sit"), C("you", 0.72, facing=-1, face="sweaty", from_x=0.95)], props=[{"kind": "dinner_table", "x": 0.45}], mood=("sad", 0.4))
shot("Your phone buzzes. Dana.", scene="warm", set="kitchen", icon={"kind": "phone", "from": "Dana", "text": "Can you stay late tonight?"})
say("dana", "Can you stay late tonight?", "smirk", "office")
face("riley", "sad", "kitchen", "Riley looks up. Nothing's stopping you now. One word.", camera="push")
face("you", "sad", "kitchen", "You say yes.", camera="punch", sfx=[(0.0, "impact", -8)])

# ================= end card
shot("Who's the one person you can't say no to? Tell me in the comments. And subscribe.", scene="paper", end=dict(title="Can you say *no*?"), mood=("calm", 0.3))

sb = {
  "title": "What If Nobody Could Say No for 24 Hours?",
  "res": "1920x1080", "fps": 30,
  "voice": {"engine": "elevenlabs", "voice_id": "Xb7hH8MSUJpSbSDYk0k2", "stability": 0.55, "style": 0.15,
            "cast": {"m": ["TX3LPaxmHKxFdv7VOQHJ"], "f": ["cgSgspJ2msm6clMCkdW9"]},
            "espeak_voice": "en-us+m3", "wpm": 180, "pitch": 30},
  "music": "auto", "pad": 0.15,
  "characters": {k: {"voice_type": v} for k, v in dict(you="m", riley="f", dave="m", boss="m", dana="f", mike="m", tvman="m", president="m", stranger="m", teen="m",
                  waitress="f", bouncer="m", teller="f", cop="m").items()},
  "shots": S,
}
json.dump(sb, open("storyboard.json", "w"), indent=1)
words = sum(len(s["line"].split()) for s in S); spoken = sum(len(b["text"].split()) for s in S for b in s.get("bubbles", []))
print(len(S), "shots,", words, "narration words,", spoken, "character words, est", round((words + spoken) / 165, 1), "min")
