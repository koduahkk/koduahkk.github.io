"""Storyboard for 'What if every lie you told came true?' (Iffingo, ~8.5 min).

Written with the viral-video-loops method: every line closes a loop and opens the next.
Bubbles with lie=N are lies: drawn with a gold outline, and the LIES TODAY counter ticks to N when they finish.
Shots with came=True show a lie coming true (gold burst + power-up sound).
Extra fields read only by the aiTrends bridge (tools/build_shots.py): set, sfx, mood, glitch, alarm, lie, came, nolies.
"""
import json
def C(who, x, **k): return dict(who=who, x=x, **k)
S = []
def shot(line, **k): S.append(dict(line=line, **k))
card = lambda line, heading, icon, **k: shot(line, scene="card", heading=heading, icon=icon, **k)
paper = lambda line, title, **k: shot(line, scene="paper", title=title, hide_title=True, **k)
def phone(line, frm, text, set_="bedroom", **k): shot(line, scene="warm", set=set_, icon={"kind": "phone", "from": frm, "text": text}, **k)
def B(who, text, **k): return dict(who=who, text=text, speak=True, **k)
def L(n, text): return dict(who="you", text=text, speak=True, lie=n)          # a lie, said out loud
def face(who, f="neutral", scene="office", line="", **k):
    cu = dict(who=who, x=0.5, face=f)
    for key in ("facing", "label"):
        if key in k: cu[key] = k.pop(key)
    shot(line, scene=scene, closeup=cu, **k)

# ================= COLD OPEN — 7:02
shot("At seven oh two tomorrow morning, you'll call your boss and tell him you're sick.", scene="warm", clock="7:02 AM", cast=[C("you", 0.55, face="smirk", pose="phone")], mood=("playful", 0.35))
face("you", "smirk", "warm", bubbles=[L(1, "Hey Greg. I can't come in today. I've got a terrible fever.")])
face("you", "happy", "warm", "You're not sick. You feel great.")
face("you", "confused", "warm", "Then you hang up, and the room starts spinning.", came=True, camera="punch")
card("A hundred and three degrees.", "", {"kind": "number", "text": "103°|FAHRENHEIT"}, alarm=True)
face("you", "scared", "warm", "Thirty seconds ago, you were fine.", camera="push")
card("Here's what you don't know yet. Starting this morning, every lie you say out loud comes true.", "Every *lie*", {"kind": "xstamp", "text": "LIE", "flip": "TRUE"}, mood=("mystery", 0.4))
paper("Every single one.", "Every *single* one.")
card("The average person tells about two lies a day.", "", {"kind": "number", "text": "2|LIES A DAY"})
card("Today, you'll tell twelve.", "", {"kind": "number", "text": "12|LIES TODAY"}, alarm=True)
card("One will make you rich.", "One makes you *rich*", "chart_up")
card("One will get your best friend in trouble.", "One gets a friend *in trouble*", {"kind": "crowd", "color": "#e0475b"})
face("you", "nervous", "night", "And at eleven fifty eight tonight, the person you love most will ask you one simple question, and you'll be too scared to answer.", set="bedroomNight", camera="push")
paper("", "What if every lie *came true*?", sfx=[(0.0, "impact", -8)])

# ================= 6:59 — REWIND
shot("But let's go back three minutes. Six fifty nine.", scene="night", set="hallway", clock="6:59 AM", cast=[C("you", 0.6, face="sleepy")], nolies=True, mood=("calm", 0.3))
shot("You walk past the hallway. Riley's on the phone with her sister.", scene="night", set="hallway", cast=[C("riley", 0.32, face="smile", pose="phone"), C("you", 0.72, facing=-1, face="sleepy", from_x=0.95)], nolies=True)
face("riley", "smile", "night", set="hallway", bubbles=[B("riley", "No. He never lies to me. Never.")], nolies=True)
face("you", "smile", "night", "You smile. You don't think about it.", set="hallway", nolies=True)
paper("Remember that sentence. It's the most important thing anyone says all day.", "*Remember* that.", sfx=[(0.0, "stinger", -10)])

# ================= 7:04 — THE FEVER / RULES
phone("Back to the fever. You grab your phone and text Greg: just kidding, feeling better.", "To: Greg · Boss", "jk feeling better!", clock="7:04 AM", mood=("playful", 0.35))
card("Nothing happens. Still a hundred and three.", "", {"kind": "number", "text": "103°|STILL"}, alarm=True)
face("you", "thinking", "warm", "So you try something stupid. Out loud, to an empty room.")
face("you", "determined", "warm", bubbles=[L(2, "I'm feeling much better.")])
face("you", "shocked", "warm", "The fever's gone. Not slowly. Instantly. Like someone flipped a switch.", came=True, camera="punch")
card("Rule one. Only lies you say out loud.", "Rule *one*", {"kind": "text", "text": "1"})
card("Texting doesn't count. Thinking doesn't count. Your voice is the trigger.", "Out *loud*", {"kind": "xstamp", "text": "TEXT"})
card("Rule two. They come true the second you finish the sentence. Completely.", "Rule *two*", {"kind": "text", "text": "2"})
card("And there's no taking them back, unless you lie again.", "No *take-backs*", {"kind": "loop", "a": "LIE", "b": "UNDO"})

# ================= 7:30 — BREAKFAST
shot("Seven thirty. Riley's in the kitchen, holding an empty donut box.", scene="kitchen", clock="7:30 AM", cast=[C("riley", 0.35, face="confused", pose="hold"), C("you", 0.68, facing=-1, face="nervous")])
face("riley", "confused", "kitchen", bubbles=[B("riley", "Did you eat the last donut?")])
face("you", "nervous", "kitchen", "You did. At midnight. Standing in the dark.")
face("you", "smirk", "kitchen", bubbles=[L(3, "Nope. Wasn't me.")])
card("The box in her hands gets heavier. One donut. Sitting right there. Sprinkles and everything.", "One *donut*", {"kind": "donut"}, came=True)
face("riley", "confused", "kitchen", bubbles=[B("riley", "Huh. I could have sworn...")])
face("riley", "smile", "kitchen", "Then she smiles, and says the words that stop your heart.")
face("riley", "joy", "kitchen", bubbles=[B("riley", "Happy anniversary, by the way.")])
card("Five years. Today.", "", {"kind": "number", "text": "5|YEARS TODAY"})
face("you", "shocked", "kitchen", "You forgot. Completely.", camera="punch", sfx=[(0.0, "stinger", -10)])
face("you", "nervous", "kitchen", bubbles=[L(4, "I didn't forget! Your present's... in the car.")])
face("you", "worried", "kitchen", "You don't have a present. You don't know what's in the car now.")
paper("Neither do we. Not yet.", "What's in the *car*?")
face("riley", "smile", "kitchen", bubbles=[B("riley", "Don't worry. I'm not mad.")])
face("riley", "happy", "kitchen", "And weirdly, she isn't. Not even a little.")
paper("Remember that too.", "Remember *that* too.")

# ================= 8:15 — LATE
shot("Eight fifteen. You missed the bus.", scene="street", clock="8:15 AM", cast=[C("you", 0.6, face="worried", pose="handsOnHead")], sfx=[(0.3, "carpass", -16)])
phone("Mike calls.", "Mike", "Incoming call...", set_="street")
face("mike", "worried", "office", bubbles=[B("mike", "Dude, where are you? Greg's asking for you.")])
face("you", "nervous", "street", bubbles=[L(5, "I'm almost there. Two minutes away.")])
shot("Your ears pop. The street changes.", scene="city", cast=[C("you", 0.5, face="shocked")], came=True, camera="punch", sfx=[(0.0, "glitch", -10)])
shot("You're standing outside your office. Exactly two minutes away.", scene="city", cast=[C("you", 0.4, face="confused")])
card("Twelve miles from where you were one second ago.", "", {"kind": "number", "text": "12|MILES IN 1 SECOND"})
face("you", "awe", "city", "That's when it clicks.")
card("Lies don't just change facts. They change the whole world to fit them.", "The *whole world*", {"kind": "globe"}, mood=("tension", 0.35))

# ================= 9:00 — THE MEETING
shot("Nine A.M. Greg is staring at you.", scene="office", clock="9:00 AM", cast=[C("boss", 0.3, face="angry", pose="hips"), C("you", 0.7, facing=-1, face="nervous")])
face("boss", "angry", "office", bubbles=[B("boss", "Did you finish the quarterly report? It was due Friday.")])
face("you", "nervous", "office", "You didn't start it.")
face("you", "smirk", "office", bubbles=[L(6, "Yep. It's on your desk.")])
card("It is. Forty pages. Charts. Color coded.", "*Forty* pages", "chart_up", came=True)
shot("Greg flips through it like it's a love letter.", scene="office", cast=[C("boss", 0.35, face="joy", pose="hold"), C("you", 0.68, facing=-1, face="smile")])
face("boss", "joy", "office", bubbles=[B("boss", "This is the best work you've ever done.")])
face("you", "smile", "office", "You've never seen it before in your life.")
face("you", "smirk", "office", "And right now, be honest, you've already picked the first lie you'd tell.", camera="push")
card("The job. The money. Someone's heart.", "Your *first* lie?", {"kind": "text", "text": "?"})
paper("Hold that thought. Because you're about to find out what it costs.", "What does it *cost*?")

# ================= 10:30 — THE PRINTER
shot("Ten thirty. You jam the printer. Not a little jam.", scene="office", clock="10:30 AM", cast=[C("you", 0.5, face="nervous", pose="reach")], props=[{"kind": "printer", "x": 0.62}], mood=("tension", 0.4))
shot("Something snaps, and a plastic piece falls into your hand.", scene="office", cast=[C("you", 0.5, face="scared", pose="holdFront")], props=[{"kind": "printer", "x": 0.62, "broken": True}], sfx=[(0.3, "hit", -10)])
face("boss", "angry", "office", bubbles=[B("boss", "Who broke the printer?")])
shot("Everyone turns. You panic.", scene="office", cast=[C("mike", 0.2, face="surprised"), C("dana", 0.4, face="surprised"), C("you", 0.62, face="scared"), C("boss", 0.84, facing=-1, face="angry")], camera="punch")
face("you", "nervous", "office", bubbles=[L(7, "Mike did.")])
shot("The piece is gone from your hand. It's in Mike's.", scene="office", cast=[C("mike", 0.4, face="confused", pose="holdFront"), C("you", 0.66, facing=-1, face="nervous")], came=True)
face("mike", "confused", "office", bubbles=[B("mike", "What? I didn't... Why am I holding this?")])
face("boss", "angry", "office", bubbles=[B("boss", "Mike. My office. Now.")])
face("mike", "sad", "office", "Mike looks at you.")
face("you", "sad", "office", "You look at the floor.")
card("Lie number seven. The first one that feels bad.", "", {"kind": "number", "text": "7|THE FIRST ONE THAT HURTS"})

# ================= 12:30 — THE LOTTERY
shot("Twelve thirty. Lunch with Mike. He got a written warning. He's barely talking.", scene="city", clock="12:30 PM", cast=[C("mike", 0.38, face="sad"), C("you", 0.64, facing=-1, face="worried")], mood=("calm", 0.3))
face("mike", "sad", "city", bubbles=[B("mike", "Weirdest day of my life, man. I don't even remember touching that printer.")])
face("you", "thinking", "city", "You want to make him laugh. So you say the biggest lie you can think of.")
face("you", "happy", "city", bubbles=[L(8, "Cheer up. I won the lottery last night. Lunch is on me.")])
phone("Your phone buzzes. Your bank.", "Bank", "Deposit received: $2,400,000.00", set_="city", came=True)
card("Two million, four hundred thousand dollars.", "", {"kind": "number", "text": "$2.4M|IN YOUR ACCOUNT"}, mood=("triumph", 0.4))
face("mike", "surprised", "city", bubbles=[B("mike", "Wait. Why are you shaking?")])
face("you", "joy", "city", "For about ten minutes, you're the luckiest person alive.")
card("A house. A car. A boat you don't even need.", "A *boat*?", "chart_up")
face("you", "thinking", "city", "And then a tiny question ruins everything.", mood=("mystery", 0.45))
paper("Where did the money come from?", "Where did it *come from*?", sfx=[(0.0, "stinger", -8)])

# ================= 2:00 PM — RULE THREE
shot("Two P.M. The answer is on the news.", scene="office", clock="2:00 PM", cast=[C("you", 0.5, face="worried", pose="phone")])
face("linda", "sad", "city", "A grandmother across town bought a winning ticket on Sunday.", label="Breaking news")
card("At twelve thirty one today, it vanished from her hand.", "", {"kind": "number", "text": "12:31|PM"}, alarm=True)
face("linda", "cry", "city", bubbles=[B("linda", "It was right here. I was going to fix my roof. Help my grandkids.")], label="Breaking news")
card("Twelve thirty one. One minute after your lie.", "*One minute* after", {"kind": "loop", "a": "12:30", "b": "12:31"})
shot("Then you hear crying from the next desk. Dana.", scene="office", cast=[C("dana", 0.35, face="cry"), C("you", 0.66, facing=-1, face="worried")], mood=("sad", 0.35))
face("dana", "cry", "office", bubbles=[B("dana", "My report is gone. The whole folder. I worked on it all weekend for Greg.")])
card("Forty pages. Charts. Color coded.", "*Her* report", "chart_down")
card("Rule three. Lies don't create anything. They take.", "Rule *three*", {"kind": "text", "text": "3"}, sfx=[(0.0, "impact", -8)])
card("Every lie that comes true makes something else stop being true.", "They *take*", {"kind": "xstamp", "text": "TRUE"})

# ================= 2:30 — THE VOICEMAIL (pattern interrupt)
phone("Two thirty. Your phone rings. Unknown number. It goes to voicemail.", "Unknown number", "New voicemail (0:07)", set_="office", clock="2:30 PM", mood=("dark", 0.45), sfx=[(0.1, "phonering", -12)])
shot("", scene="city", set="cityNight", closeup=dict(who="stranger", x=0.5, face="smirk"), bubbles=[B("stranger", "You've noticed by now. Whatever you've said today, at midnight, it stays said. Forever.")], sfx=[(0.0, "glitch", -10)])
face("you", "scared", "office", "The line clicks. You call back.")
phone("The number doesn't exist.", "Unknown number", "This number is not in service.", set_="office", sfx=[(0.3, "buzz", -14)])
paper("Rule four.", "Rule *four*.", glitch=True, sfx=[(0.0, "glitch", -8)])
card("At midnight, every lie becomes permanent.", "", {"kind": "number", "text": "12:00|PERMANENT"}, alarm=True)
card("Linda's ticket. Dana's weekend. Mike's warning. Forever.", "*Forever*", {"kind": "crowd", "color": "#e0475b"})
card("You have nine and a half hours to un-say everything.", "", {"kind": "number", "text": "9.5|HOURS LEFT"}, mood=("action", 0.4))
face("you", "determined", "office", "And there's only one way to undo a lie.", camera="push")
paper("Another lie.", "Another *lie*.", sfx=[(0.0, "impact", -8)])

# ================= 3:00-5:00 — UNDOING IT
shot("Three P.M. You start with the money. You lock yourself in the bathroom and say it to the mirror.", scene="warm", set="bathroom", clock="3:00 PM", cast=[C("you", 0.4, face="determined")])
face("you", "determined", "warm", set="bathroom", bubbles=[L(9, "I never won the lottery.")])
phone("Your balance drops to forty three dollars and twelve cents.", "Bank", "Balance: $43.12", set_="bathroom", came=True)
face("linda", "joy", "city", "Across town, a grandmother is screaming. The ticket is back in her hand.", label="Breaking news", sfx=[(0.3, "cheer", -16)])
shot("Four P.M. You walk into Greg's office.", scene="office", clock="4:00 PM", cast=[C("boss", 0.32, face="happy", pose="hold"), C("you", 0.66, facing=-1, face="nervous", from_x=0.95)])
face("you", "nervous", "office", bubbles=[L(10, "That report? I never finished it.")])
shot("The folder on his desk is gone. Back on Dana's laptop. She gasps.", scene="office", cast=[C("dana", 0.4, face="shocked", pose="handsOnHead")], came=True)
face("boss", "confused", "office", "Greg stares at you.", bubbles=[B("boss", "Then what did I just read?")])
face("you", "sad", "office", "You don't have an answer. And for the first time today, you don't make one up.", camera="push")
face("boss", "angry", "office", bubbles=[B("boss", "We'll talk about this tomorrow.")])
shot("Five P.M. Mike's warning letter is still on his desk.", scene="office", clock="5:00 PM", cast=[C("mike", 0.36, face="sad"), C("you", 0.66, facing=-1, face="determined")])
face("you", "determined", "office", bubbles=[L(11, "Mike didn't break the printer.")])
shot("The letter goes blank. The plastic piece is back in your hand.", scene="office", cast=[C("you", 0.5, face="sad", pose="holdFront")], came=True)
shot("So you walk into Greg's office for the second time today.", scene="office", cast=[C("boss", 0.32, face="neutral"), C("you", 0.66, facing=-1, face="nervous", from_x=0.95)])
face("you", "sad", "office", bubbles=[B("you", "It was me. I broke it.")])
face("you", "neutral", "office", "That one's true. Nothing glows. Nothing moves. It just costs you.", mood=("hopeful", 0.35))
face("boss", "smirk", "office", bubbles=[B("boss", "You're really having a day, huh?")])
shot("", scene="office", cast=[C("mike", 0.36, face="joy", pose="wave"), C("you", 0.64, facing=-1, face="smile")], bubbles=[B("mike", "Thanks, man. I owe you lunch. Real lunch.")])

# ================= 9:00 PM — MOM
phone("Nine P.M. Your mom calls. She always calls on Thursdays.", "Mom", "Incoming call...", set_="bedroomNight", clock="9:00 PM", mood=("playful", 0.3))
face("you", "neutral", "night", set="bedroomNight", bubbles=[B("mom", "Are you eating properly, sweetheart?")])
face("you", "nervous", "night", "You're eating cereal. For dinner. For the third night in a row.", set="bedroomNight")
face("you", "smile", "night", set="bedroomNight", bubbles=[L(12, "Yes, Mom. Vegetables every day.")])
card("There's a salad in your bowl. Floating in the milk.", "A *salad*", {"kind": "salad"}, came=True)
card("Lie number twelve.", "", {"kind": "number", "text": "12|LIES TODAY"})
paper("That's it. No more lies. Not one. Not tonight.", "*No more* lies.")

# ================= 11:00 PM — THE PRESENT
shot("Eleven P.M. Riley walks in holding a small box.", scene="night", set="bedroomNight", clock="11:00 PM", cast=[C("riley", 0.34, face="happy", pose="hold", from_x=0.05), C("you", 0.66, facing=-1, face="nervous")], mood=("hopeful", 0.35))
face("riley", "joy", "night", set="bedroomNight", bubbles=[B("riley", "I checked the car. You actually got me something.")])
face("you", "nervous", "night", "Lie number four. You forgot about it. You have no idea what's inside.", set="bedroomNight", camera="push")
card("She opens it. A snow globe.", "A *snow globe*", {"kind": "snowglobe"})
shot("From the little shop where you had your first date.", scene="warm", icon={"kind": "photo", "text": "Our first date", "who": ["you", "riley"], "adult": True})
face("riley", "smile", "night", "She picked it up that night, five years ago, and put it back because it cost too much.", set="bedroomNight")
face("you", "surprised", "night", "You never bought it. You didn't even remember it.", set="bedroomNight")
paper("The lie did.", "The *lie* did.")
face("riley", "joy", "night", set="bedroomNight", bubbles=[B("riley", "You remembered.")])
face("you", "smile", "night", "Somewhere, a little shop is missing one snow globe. You'll pay them tomorrow. Twice.", set="bedroomNight")

# ================= 11:58 — THE QUESTION
card("Eleven fifty eight. Two minutes until everything you said today becomes permanent.", "", {"kind": "number", "text": "11:58|PM"}, alarm=True, mood=("tension", 0.4))
shot("Riley looks at you. Really looks.", scene="night", set="bedroomNight", cast=[C("riley", 0.4, face="neutral"), C("you", 0.6, facing=-1, face="nervous")], camera="push")
face("riley", "neutral", "night", set="bedroomNight", bubbles=[B("riley", "Can I ask you something? You have to be honest.")])
face("riley", "neutral", "night", set="bedroomNight", bubbles=[B("riley", "Are you happy? With us?")], camera="push", sfx=[(0.2, "heartbeat", -10)])
face("you", "scared", "night", "And you freeze.", set="bedroomNight", camera="punch")
face("you", "worried", "night", "Because lately you've been distant. Tired. Quiet.", set="bedroomNight")
card("And if yes is a lie, it will come true.", "If it's a *lie*...", {"kind": "xstamp", "text": "YES", "flip": "TRUE"})
card("You'd be happy forever, but only because a lie made you.", "*Forced* happy", {"kind": "gauge", "text": "HAPPY"})
face("you", "scared", "night", "You'd never know what you really felt.", set="bedroomNight", camera="push")
face("you", "worried", "night", "You think about saying nothing. You think about walking out the door.", set="bedroomNight")
face("you", "determined", "night", set="bedroomNight", bubbles=[B("you", "Yes.")], sfx=[(0.2, "heartbeat", -10)])
face("you", "nervous", "night", "You wait.", set="bedroomNight")
paper("Nothing glows. Nothing moves. Nothing changes.", "*Nothing* changes.")
face("you", "smile", "night", "It was true. It was always true.", set="bedroomNight", mood=("hopeful", 0.4))
face("you", "happy", "night", "You just needed the scariest day of your life to find out.", set="bedroomNight")

# ================= MIDNIGHT — THE TWIST
card("Midnight. The clock clicks over.", "", {"kind": "number", "text": "12:00|AM"}, sfx=[(0.2, "clock", -12)], mood=("mystery", 0.45))
shot("Riley takes your hand.", scene="night", set="bedroomNight", cast=[C("riley", 0.42, face="neutral"), C("you", 0.6, facing=-1, face="smile")])
face("riley", "neutral", "night", set="bedroomNight", bubbles=[B("riley", "I have to tell you something. This morning, my sister asked if you ever lie to me. And I said never.")])
shot("Six fifty nine. The hallway. You remember.", scene="night", set="hallway", clock="6:59 AM", cast=[C("riley", 0.32, face="smile", pose="phone"), C("you", 0.72, facing=-1, face="sleepy")], nolies=True, sfx=[(0.0, "freeze", -10)])
face("riley", "neutral", "night", set="bedroomNight", bubbles=[B("riley", "That was a lie. Everybody lies.")])
face("riley", "smirk", "night", set="bedroomNight", bubbles=[B("riley", "But it came true, didn't it? Every lie you told today had to become true. Because I said you never lie.")])
card("It was never your power.", "Never *yours*", {"kind": "loop", "a": "RILEY", "b": "YOU"}, sfx=[(0.0, "impact", -6)])
paper("It was hers.", "It was *hers*.")
face("riley", "neutral", "night", set="bedroomNight", bubbles=[B("riley", "It started for me last week. Someone left me a voicemail.")], mood=("dark", 0.45))
phone("Unknown number. A number that doesn't exist.", "Unknown number", "New voicemail (0:07)", set_="bedroomNight", sfx=[(0.1, "glitch", -10)])
face("you", "scared", "night", "Which means I'm not mad this morning came true.", set="bedroomNight", camera="push")
face("you", "scared", "night", "And everything she's told you all week...", set="bedroomNight")
face("riley", "smile", "night", set="bedroomNight", bubbles=[B("riley", "I love you.")], sfx=[(0.1, "shimmer", -12)])
face("you", "worried", "night", "And for the first time in five years, you don't know if that's true.", set="bedroomNight", camera="push")
paper("Or if it just became true.", "Or did it just *become* true?", glitch=True, sfx=[(0.0, "stinger", -6)])

# ================= CTA
paper("So, what's the first lie you'd tell? Tell me in the comments.", "Your *first* lie?", mood=("tension", 0.35))
shot("And then go tell someone something true.", scene="paper", end=dict(title="Was it *true*?"))

sb = {
  "title": "What if every lie you told came true?",
  "res": "1920x1080", "fps": 30,
  "voice": {"engine": "elevenlabs", "voice_id": "Xb7hH8MSUJpSbSDYk0k2", "stability": 0.55, "style": 0.15,  # narrator: Alice
            "cast": {"m": ["TX3LPaxmHKxFdv7VOQHJ"], "f": ["cgSgspJ2msm6clMCkdW9"]},  # Liam (male), Jessica (female)
            "espeak_voice": "en-us+m3", "wpm": 180, "pitch": 30},
  "music": "auto", "pad": 0.15,
  "characters": {
    "you": {"hair": "curly", "shirt": "#8fb3e0", "voice_type": "m"},
    "riley": {"hair": "ponytail", "shirt": "#f2b31a", "voice_type": "f"},
    "mike": {"hair": "afro", "shirt": "#3fb950", "voice_type": "m"},
    "boss": {"hair": "bald", "glasses": True, "jacket": "#24222c", "tie": "#d64a33", "voice_type": "m"},
    "dana": {"hair": "bun", "shirt": "#8a5ad6", "voice_type": "f"},
    "linda": {"hair": "bun", "glasses": True, "shirt": "#f29ac0", "voice_type": "f"},
    "mom": {"hair": "bun", "shirt": "#d86aa8", "voice_type": "f"},
    "stranger": {"hair": "bald", "jacket": "#1a1a22", "voice_type": "m"},
  },
  "shots": S,
}
json.dump(sb, open("storyboard.json", "w"), indent=1)
words = sum(len(s["line"].split()) for s in S); spoken = sum(len(b["text"].split()) for s in S for b in s.get("bubbles", []))
print(len(S), "shots,", words, "narration words,", spoken, "character words, est", round((words + spoken) / 175, 1), "min")
