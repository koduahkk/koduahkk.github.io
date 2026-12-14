"""Storyboard for 'What if everyone got one text from their future self?' (Stickpothesis, ~8-9 min).

Written with the viral-video-loops method: every line closes a loop and opens the next.
Extra fields read only by the aiTrends bridge (tools/build_shots.py): set, in, sfx, mood, glitch, alarm,
from (phone header). The cairo draft renderer ignores them.
"""
import json
def C(who, x, **k): return dict(who=who, x=x, **k)
S = []
def shot(line, **k): S.append(dict(line=line, **k))
card = lambda line, heading, icon, **k: shot(line, scene="card", heading=heading, icon=icon, **k)
paper = lambda line, title, **k: shot(line, scene="paper", title=title, hide_title=True, **k)
def phone(line, frm, text, set_="bedroom", **k): shot(line, scene="warm", set=set_, icon={"kind": "phone", "from": frm, "text": text}, **k)
def B(who, text, **k): return dict(who=who, text=text, speak=True, **k)
YOU = "You · 1 year from now"

# ================= HOOK: open the big loop in the first line, then a promise
card("Tomorrow at nine A.M., eight billion phones buzz at the exact same second.", "Every *phone* on Earth", "globe", mood=("mystery", 0.4))
phone("Every message is from the same sender.", "???", "1 new message")
shot("The person holding the phone. One year from now.", scene="warm", closeup=dict(who="you", x=0.5, face="shocked"), camera="punch")
card("One text. One chance to warn yourself about anything.", "", {"kind": "number", "text": "1|MESSAGE"})
phone("Yours is only three words long.", YOU, "███ █████ ███")
paper("And by the end of this video, you'll understand why future you was so scared.", "What if your *future self* texted you?")
shot("By tonight, one market will crash, one wedding will be cancelled, and you will lose your best friend.", scene="warm", closeup=dict(who="you", x=0.5, face="worried"), camera="push")
paper("Almost.", "*Almost*.")

# ================= RULES
shot("Tuesday. Eight fifty nine A.M.", scene="warm", clock="TUESDAY 8:59 AM", cast=[C("you", 0.6, face="sleepy")])
shot("You're brushing your teeth when your phone starts buzzing on the sink.", scene="night", set="bathroom", cast=[C("you", 0.4, face="surprised", facing=1)])
phone("Not a call. A text.", "???", "1 new message", set_="bathroom")
phone("The sender's name is your name.", "From: YOU", "1 new message", set_="bathroom")
phone("And the time stamp says: one year from today.", "From: YOU", "Sent: one year from today", set_="bathroom")
card("It didn't come through any network. Phone companies can't explain it. Scientists can't explain it.", "*No* network", {"kind": "xstamp", "text": "SIGNAL"})
card("Here's how it works.", "The *rules*", {"kind": "number", "text": "4|RULES"})
card("Everyone gets exactly one message. No replies. No second chances.", "Only *one*", {"kind": "xstamp", "text": "REPLY"})
card("It's always from you. Always one year in the future.", "Always *you*", {"kind": "phone", "text": "From: You. Sent: one year from now."})
card("And it's always about the one thing you'd most want to change.", "The *one thing*", {"kind": "gauge", "text": "REGRET"})
paper("There's a fourth rule. Nobody knows it yet.", "Rule *four*?")
phone("Your thumb hovers over the message.", YOU, "███ █████ ███", set_="bathroom")
shot("And then you hear screaming from the street.", scene="night", set="hallway", cast=[C("you", 0.65, facing=-1, face="shocked", mark="!")], camera="punch")

# ================= PUBLIC CHAOS (escalating)
shot("Your neighbor is standing on his lawn, in his bathrobe, holding his phone.", scene="street", cast=[C("neighbor", 0.4, face="shocked", pose="phone"), C("you", 0.75, facing=-1, face="confused")], mood=("playful", 0.4))
shot("", scene="street", closeup=dict(who="neighbor", x=0.5, face="scared"), bubbles=[B("neighbor", "It says SELL THE HOUSE. NOW.")])
shot("By nine oh five, there's a 'for sale' sign on his lawn.", scene="street", clock="9:05 AM", cast=[C("neighbor", 0.3, face="nervous")], props=[{"kind": "sign", "x": 0.55}])
shot("By nine ten, there are six.", scene="street", clock="9:10 AM", props=[{"kind": "sign", "x": x} for x in (0.12, 0.3, 0.47, 0.63, 0.8, 0.95)], cast=[C("you", 0.55, face="shocked")])
shot("Nobody knows what their future self saw. But nobody wants to find out.", scene="street", closeup=dict(who="neighbor", x=0.5, face="worried"))
card("House prices on your street drop forty percent before breakfast.", "*-40%* before breakfast", "chart_down")
shot("Across town, it's even weirder.", scene="city", cast=[])
shot("An influencer with twelve million followers reads hers live, on camera.", scene="city", cast=[C("influencer", 0.5, face="happy", pose="phone")])
shot("", scene="city", closeup=dict(who="influencer", x=0.5, face="worried"), bubbles=[B("influencer", "It says... delete the video.")])
shot("Which video? She has three thousand.", scene="city", closeup=dict(who="influencer", x=0.5, face="confused"), camera="push")
card("So she deletes all of them. In front of everyone.", "Delete *everything*", {"kind": "xstamp", "text": "3,000 VIDEOS"})
card("And gains two million followers by lunch.", "", {"kind": "number", "text": "+2M|FOLLOWERS"})
shot("A sixteen year old named Leo gets six numbers. Nothing else. Just six numbers.", scene="city", cast=[C("leo", 0.5, face="surprised", pose="phone")])
phone("Lottery numbers. Obviously.", "From: Leo · 1 year from now", "4  11  19  23  38  42", set_="city")
shot("So he buys a ticket. And posts the numbers online, because he's sixteen.", scene="city", closeup=dict(who="leo", x=0.5, face="joy"))
card("Forty thousand people buy the same numbers. The numbers win.", "", {"kind": "number", "text": "40,000|WINNERS"})
card("The jackpot gets split forty thousand ways. Everyone wins eleven dollars.", "Everyone wins *$11*", {"kind": "text", "text": "$11"})
shot("Your grandma gets a text that says: call your sister.", scene="kitchen", cast=[C("grandma", 0.5, face="surprised", pose="phone")])
shot("She hasn't spoken to her sister in thirty one years.", scene="kitchen", closeup=dict(who="grandma", x=0.5, face="sad"), camera="push")
shot("", scene="kitchen", closeup=dict(who="grandma", x=0.5, face="nervous"), bubbles=[B("grandma", "Hello, Rose? It's me.")])
shot("At your office, nobody is working.", scene="office", cast=[C("mike", 0.2, face="shocked", pose="phone"), C("dana", 0.45, face="worried", pose="phone"), C("boss", 0.75, face="scared", pose="handsOnHead")])
shot("Dana from marketing is staring at her phone. Her fiance is standing right next to her.", scene="office", cast=[C("dana", 0.4, face="shocked", pose="phone"), C("fiance", 0.62, facing=-1, face="happy")])
shot("", scene="office", closeup=dict(who="dana", x=0.5, face="shocked"), bubbles=[B("dana", "It says... don't marry him.")])
shot("He reads it over her shoulder.", scene="office", closeup=dict(who="fiance", x=0.5, face="shocked", facing=-1), camera="punch")
shot("", scene="office", closeup=dict(who="fiance", x=0.5, face="nervous", facing=-1), bubbles=[B("fiance", "Babe. It's probably a typo.")])
shot("It is not a typo.", scene="office", closeup=dict(who="dana", x=0.5, face="neutral"), camera="static")
shot("Mike from accounting got the shortest text in history.", scene="office", closeup=dict(who="mike", x=0.5, face="neutral", facing=-1))
phone("Buy milk.", "From: Mike · 1 year from now", "Buy milk.", set_="office")
shot("", scene="office", closeup=dict(who="mike", x=0.5, face="angry", facing=-1), bubbles=[B("mike", "A whole YEAR and that's it?")])
shot("Your boss's text says: be nicer to them. So he orders pizza for the entire office.", scene="office", cast=[C("boss", 0.5, face="smile", pose="holdFront")])
shot("Nobody eats it. Everyone thinks it's a test.", scene="office", cast=[C("mike", 0.3, face="nervous"), C("dana", 0.7, facing=-1, face="nervous")])
shot("Nobody laughs. Because two hundred million people just got texts that say 'sell'.", scene="office", cast=[C("boss", 0.5, face="scared", pose="handsOnHead")], mood=("tension", 0.45))
card("The stock market drops faster than it ever has.", "Everyone *sells*", "chart_down")
card("At ten thirty, the stock exchange shuts down.", "", {"kind": "number", "text": "10:30|MARKETS CLOSED"}, alarm=True)
shot("Meanwhile, a presidential candidate opens his message on live TV.", scene="city", closeup=dict(who="politician", x=0.5, face="nervous"))
phone("Two words. Don't run.", "From: The Candidate · 1 year from now", "Don't run.", set_="city")
card("He drops out of the race twenty minutes later.", "He *drops out*", {"kind": "xstamp", "text": "VOTE 2028"})
shot("And in a small town in Ohio, a man named Greg gets a text with one word.", scene="street", cast=[C("greg", 0.5, face="neutral", pose="phone")])
phone("Run.", "From: Greg · 1 year from now", "RUN.", set_="street")
shot("Not run from what. Not run where. Just, run.", scene="street", closeup=dict(who="greg", x=0.5, face="scared"), camera="punch")
shot("So Greg starts running.", scene="street", cast=[C("greg", 0.6, from_x=-0.2, face="scared")])
paper("Remember Greg. He matters later.", "Remember *Greg*.")

# ================= PATTERN INTERRUPT: rule four
paper("Then, at noon, the whole world learns rule number four.", "Rule number *four*.", glitch=True, sfx=[(0.0, "glitch", -8)])
phone("A woman named Priya gets a text that says: don't have lunch with Ben.", "From: Priya · 1 year from now", "Don't have lunch with Ben.", set_="office")
shot("So she skips lunch, and eats at her desk.", scene="office", clock="12:00 PM", cast=[C("priya", 0.35, face="neutral")])
phone("Ben's text says: don't have lunch with Priya.", "From: Ben · 1 year from now", "Don't have lunch with Priya.", set_="office")
shot("So Ben eats at his desk too. The desk right next to hers.", scene="office", cast=[C("priya", 0.35, face="neutral"), C("ben", 0.62, facing=-1, face="neutral")])
shot("", scene="office", cast=[C("priya", 0.35, face="surprised"), C("ben", 0.62, facing=-1, face="smile")], bubbles=[B("ben", "Is that... a tuna sandwich?"), B("priya", "Yeah?")])
shot("They talk for three hours.", scene="office", clock="3:00 PM", cast=[C("priya", 0.38, face="joy"), C("ben", 0.6, facing=-1, face="happy")])
card("Rule four: running from the future is exactly how you walk into it.", "You *can't* dodge it", "loop")
shot("Which means whatever your text is warning you about...", scene="office", closeup=dict(who="you", x=0.5, face="worried"), camera="push")
paper("might happen because you read it.", "Don't *read* it.")
shot("A man in Texas got a text that said: don't get on the bus. So he walked to work instead.", scene="street", cast=[C("tex", 0.5, face="nervous")], mood=("playful", 0.35))
shot("And he walked straight into the bus.", scene="street", closeup=dict(who="tex", x=0.5, face="shocked"), camera="punch", sfx=[(0.5, "hit", -8)])
card("He's fine. Bruised ego. Two broken toes. Future him was trying to warn him about exactly this.", "Two *broken toes*", {"kind": "number", "text": "2|TOES"})

# ================= YOUR TEXT (the big loop pays off, and opens a bigger one)
shot("It's three P.M. And you still haven't opened yours.", scene="office", clock="3:00 PM", cast=[C("you", 0.5, face="nervous", pose="phone")], props=[])
shot("", scene="office", cast=[C("mike", 0.3, face="smirk"), C("you", 0.65, facing=-1, face="nervous", pose="phone")], bubbles=[B("mike", "So? What does yours say?")])
shot("You lock yourself in the bathroom. You take a breath.", scene="night", set="bathroom", cast=[C("you", 0.4, face="nervous", pose="phone")])
shot("You open it.", scene="night", set="bathroom", closeup=dict(who="you", x=0.5, face="worried"), camera="push")
phone("Three words.", YOU, "Don't trust Sam.", set_="bathroom", sfx=[(0.4, "stinger", -7)])
paper("Don't. Trust. Sam.", "Don't trust *Sam*.")
shot("Sam. Your best friend since you were nine years old.", scene="warm", icon={"kind": "photo", "text": "Summer camp, 2009", "who": ["you", "sam"]}, mood=("sad", 0.3))
shot("Sam, who drove four hours in a snowstorm to help you move.", scene="street", cast=[C("sam", 0.35, face="happy", pose="holdFront"), C("you", 0.65, facing=-1, face="happy", pose="holdFront")])
card("Sam, who has never once forgotten your birthday.", "Never *forgot*", {"kind": "heart"})
shot("So why would future you be scared of Sam?", scene="night", set="bathroom", closeup=dict(who="you", x=0.5, face="confused"))
card("There's only one way to find out. You're going to test her.", "Test *Sam*", {"kind": "number", "text": "3|TESTS"}, mood=("tension", 0.4))

# ================= THE TESTS
card("Test number one. Money.", "Test one: *money*", {"kind": "text", "text": "$"})
phone("You text Sam that you lost your wallet, and you need two hundred dollars. Today.", "To: Sam", "Lost my wallet. Need $200 today?", set_="bedroom")
phone("Four seconds later, Sam sends three hundred.", "Sam", "Sent you $300. Keep the extra. You okay??", set_="bedroom")
shot("You feel a little sick.", scene="warm", closeup=dict(who="you", x=0.5, face="sad"))
card("Test number two. Secrets.", "Test two: *secrets*", {"kind": "text", "text": "SHH"})
shot("You tell Sam you're quitting your job. You tell nobody else.", scene="kitchen", cast=[C("you", 0.38, face="nervous"), C("sam", 0.64, facing=-1, face="surprised")], bubbles=[B("you", "I'm quitting. Don't tell anyone.")])
shot("", scene="kitchen", closeup=dict(who="sam", x=0.5, face="smile", facing=-1), bubbles=[B("sam", "Your secret dies with me.")])
shot("You wait for the whisper in the hallway. For the look from your boss. For the call.", scene="office", cast=[C("you", 0.5, face="nervous")], camera="push")
card("If it spreads, you'll know.", "Watch it *spread*", "crowd")
card("Two hours pass. Then four.", "", {"kind": "number", "text": "4|HOURS"})
shot("Nobody at work knows. Not even Dana, and Dana knows everything.", scene="office", closeup=dict(who="dana", x=0.5, face="neutral"))
card("Test number three. The one you're not proud of.", "Test three: *her phone*", {"kind": "phone", "text": "Sam's phone. Unlocked."})
shot("Sam runs out to grab pizza. Her phone is on your couch. Unlocked.", scene="kitchen", clock="8:00 PM", cast=[C("you", 0.6, face="nervous")])
shot("You know you shouldn't. You do it anyway.", scene="kitchen", closeup=dict(who="you", x=0.5, face="nervous"), camera="push")
phone("There's a group chat. It's called: Operation You.", "Group chat: OPERATION: YOU", "14 members", set_="kitchen")
card("Fourteen people. Messages going back three weeks.", "*14* people", {"kind": "crowd", "color": "#e0475b"})
phone("And the last message says: don't let them find out. Friday.", "Group chat: OPERATION: YOU", "Don't let them find out. Friday.", set_="kitchen", sfx=[(0.5, "heartbeat", -10)])
card("Friday is in three days.", "", {"kind": "number", "text": "3|DAYS"}, alarm=True)
shot("And that's when Sam walks back in.", scene="kitchen", cast=[C("sam", 0.35, from_x=-0.15, face="happy", pose="holdFront"), C("you", 0.65, facing=-1, face="shocked", pose="phone")], sfx=[(0.1, "footstep", -12)])
shot("", scene="kitchen", closeup=dict(who="sam", x=0.5, face="confused"), bubbles=[B("sam", "Why do you have my phone?")])
shot("You don't answer. You just leave.", scene="street", cast=[C("you", 0.45, from_x=0.1, face="sad")])
phone("Your phone buzzes. It's Sam. Are you okay? Did I do something?", "Sam", "Are you okay?? Did I do something?", set_="street")
shot("You don't reply. For the first time in twenty years, you don't reply.", scene="street", closeup=dict(who="you", x=0.5, face="sad"), camera="push")

# ================= MID-POINT RE-HOOK (Greg callback + doubt)
shot("Outside, the world is still falling apart.", scene="street", props=[{"kind": "sign", "x": x} for x in (0.15, 0.4, 0.85)], cast=[C("you", 0.6, face="sad")])
shot("And Greg runs past you. Still running. Eleven hours now.", scene="street", cast=[C("greg", 0.55, from_x=1.2, facing=-1, face="sad")])
shot("Nobody knows why. Including Greg.", scene="street", closeup=dict(who="greg", x=0.5, face="sleepy"))
shot("You get home. You sit in the dark.", scene="night", cast=[C("you", 0.55, face="sad")])
card("The news is full of texts. Grandma reunites with sister after thirty one years. Man still running, nobody knows why.", "The *news*", {"kind": "phone", "text": "BREAKING: Man still running. Day 1."})
phone("You type a message to Sam. We need to talk.", "To: Sam", "We need to talk.", set_="bedroomNight")
phone("Then you delete it.", "To: Sam", "", set_="bedroomNight")
card("A secret group. A deadline. And a warning from yourself.", "It all *fits*", {"kind": "phone", "text": "Don't trust Sam. Operation: You. Friday."})
shot("Future you was right.", scene="night", closeup=dict(who="you", x=0.5, face="cry"), camera="push")
paper("Or was it?", "Or *was* it?")

# ================= THE TWIST
shot("Wednesday morning. Your company announces a new manager.", scene="office", clock="WEDNESDAY 9:00 AM", cast=[C("boss", 0.3, face="happy", pose="explain"), C("samantha", 0.55, face="smile"), C("you", 0.82, facing=-1, face="sleepy")], mood=("mystery", 0.45))
shot("", scene="office", closeup=dict(who="boss", x=0.5, face="happy"), bubbles=[B("boss", "Everyone, meet Samantha!")])
shot("Samantha Cole. From head office.", scene="office", closeup=dict(who="samantha", x=0.5, face="smile", label="Samantha"))
shot("", scene="office", closeup=dict(who="samantha", x=0.5, face="smile"), bubbles=[B("samantha", "Please. Call me Sam.")])
paper("Sam.", "*Sam*.", sfx=[(0.0, "stinger", -6)])
shot("She smiles at everyone. She shakes your hand.", scene="office", cast=[C("samantha", 0.42, face="smile", pose="reach"), C("you", 0.62, facing=-1, face="nervous")])
phone("And as she turns, you see her own text, from future her.", "From: Samantha · 1 year from now", "Fire them before they find out.", set_="office", sfx=[(0.6, "heartbeat", -10)])
shot("Fire them before they find out. Find out what?", scene="office", closeup=dict(who="you", x=0.5, face="confused"), camera="push")
shot("That night, you and Mike stay late, and dig through everything.", scene="office", clock="11:00 PM", cast=[C("you", 0.38, face="thinking"), C("mike", 0.62, facing=-1, face="thinking")])
card("And you find it.", "The *numbers*", "chart_down")
card("Samantha has been moving money out of the company. For two years.", "", {"kind": "number", "text": "$4.2M|MISSING"}, alarm=True)
phone("Into a bank account in her own name.", "BANK TRANSFER", "Account holder: S. COLE", set_="office")
shot("Hidden as office supplies. Including nine thousand dollars of milk.", scene="office", closeup=dict(who="mike", x=0.5, face="shocked", facing=-1), camera="punch")
shot("", scene="office", closeup=dict(who="mike", x=0.5, face="angry", facing=-1), bubbles=[B("mike", "Buy milk. BUY MILK! It was a CLUE!")])
card("And your team is the only team that checks the numbers.", "Your team *checks*", "gears")
shot("That's who 'them' is. That's why she needs you gone by Friday.", scene="office", closeup=dict(who="you", x=0.5, face="shocked"), camera="punch")
paper("Future you wasn't warning you about your best friend.", "*Wrong* Sam.")
shot("Future you was warning you about her.", scene="office", closeup=dict(who="samantha", x=0.5, face="smirk"), camera="push")
shot("And you almost lost the right Sam because of it.", scene="night", closeup=dict(who="you", x=0.5, face="sad"))
phone("You scroll up. Seven texts from Sam. Each one more worried than the last.", "Sam", "7 unread messages", set_="bedroomNight")
phone("The last one just says: I'm here when you're ready.", "Sam", "I'm here when you're ready.", set_="bedroomNight")

# ================= RESOLUTION (close every loop but one)
shot("Thursday. You and Mike walk into head office with a folder.", scene="office", clock="THURSDAY 9:00 AM", cast=[C("you", 0.38, face="determined", pose="holdFront"), C("mike", 0.6, face="determined")], mood=("hopeful", 0.45))
shot("By ten, Samantha is walked out of the building.", scene="street", cast=[C("samantha", 0.4, face="angry"), C("boss", 0.68, facing=-1, face="angry", pose="point")])
shot("", scene="street", closeup=dict(who="samantha", x=0.5, face="angry"), bubbles=[B("samantha", "You have NO idea who I am!")])
shot("", scene="office", closeup=dict(who="mike", x=0.5, face="smirk", facing=-1), bubbles=[B("mike", "Yeah. We kind of do.")])
card("And your boss gives you her office.", "You got *promoted*", "chart_up")
shot("But that's not the apology you need to make.", scene="office", closeup=dict(who="you", x=0.5, face="worried"))
shot("Friday night. You knock on Sam's door.", scene="night", set="hallway", clock="FRIDAY 8:00 PM", cast=[C("you", 0.5, facing=-1, face="nervous")], sfx=[(1.2, "hit", -8), (1.5, "hit", -9)])
shot("The lights are off.", scene="night", set="hallway", closeup=dict(who="you", x=0.5, face="worried"))
shot("Then they all come on at once.", scene="kitchen", cast=[C("sam", 0.2, face="joy", pose="cheer", scale=0.8), C("dana", 0.35, face="joy", pose="cheer", scale=0.8), C("mike", 0.5, face="joy", pose="cheer", scale=0.8), C("priya", 0.65, face="joy", pose="cheer", scale=0.8), C("ben", 0.8, face="joy", pose="cheer", scale=0.8)], sfx=[(0.0, "flash", -10), (0.1, "cheer", -10)], **{"in": "flash"})
shot("", scene="kitchen", closeup=dict(who="sam", x=0.5, face="joy"), bubbles=[B("sam", "SURPRISE!")])
card("Fourteen people. Three weeks of planning. One birthday party.", "*Operation: You*", {"kind": "heart"})
shot("That's what they didn't want you to find out.", scene="kitchen", closeup=dict(who="you", x=0.5, face="cry"), camera="push")
shot("", scene="kitchen", closeup=dict(who="sam", x=0.5, face="smirk"), bubbles=[B("sam", "You read my phone, didn't you?")])
shot("", scene="kitchen", closeup=dict(who="you", x=0.5, face="sad"), bubbles=[B("you", "I'm so sorry.")])
shot("", scene="kitchen", cast=[C("you", 0.4, face="sad"), C("sam", 0.6, facing=-1, face="smile")], bubbles=[B("you", "I thought you were going to hurt me."), B("sam", "With cake?")])
shot("", scene="kitchen", closeup=dict(who="sam", x=0.5, face="happy"), bubbles=[B("sam", "Happy birthday, idiot.")])
shot("And Greg? At six P.M., Greg crosses a finish line.", scene="street", clock="6:00 PM", cast=[C("greg", 0.5, face="joy", pose="cheer")], sfx=[(0.3, "applause", -12)])
card("He signed up for a marathon a year ago. And completely forgot.", "Greg's *marathon*", {"kind": "number", "text": "26.2|MILES"})
shot("He came first.", scene="street", closeup=dict(who="greg", x=0.5, face="joy"), camera="punch")
shot("Priya and Ben have lunch together. Every single day.", scene="office", cast=[C("priya", 0.38, face="happy"), C("ben", 0.6, facing=-1, face="happy")])
shot("And Dana? She didn't marry him.", scene="office", closeup=dict(who="dana", x=0.5, face="smile"))
shot("She's dating the guy who sold his house at nine oh five.", scene="street", cast=[C("dana", 0.4, face="joy"), C("neighbor", 0.6, facing=-1, face="joy")], props=[{"kind": "sign", "x": 0.85}])
shot("Grandma and her sister are going on a cruise.", scene="kitchen", cast=[C("grandma", 0.4, face="joy"), C("rose", 0.6, facing=-1, face="joy")])
shot("Leo spent his eleven dollars on milk. For Mike.", scene="office", cast=[C("leo", 0.38, face="smile", pose="holdFront"), C("mike", 0.62, facing=-1, face="joy")])
card("Rule four works both ways. The future you're scared of is the one you build by running from it.", "Rule four, *again*", "loop")
shot("And one year from now, you'll be the one holding a phone, deciding what to send.", scene="night", closeup=dict(who="you", x=0.5, face="thinking"), camera="push")

# ================= CLIFFHANGER (one loop left open) + CTA
shot("That night, you fall asleep happier than you've been in years.", scene="night", cast=[C("you", 0.55, face="happy")], mood=("tension", 0.55))
card("At eleven fifty nine, your phone buzzes.", "", {"kind": "number", "text": "11:59|PM"}, alarm=True, sfx=[(0.2, "phonebuzz", -8)])
paper("Which is impossible. Everyone only gets one text.", "*Impossible*.", glitch=True, sfx=[(0.0, "glitch", -10)])
phone("It's from you. One year from now. Again.", YOU, "1 new message", set_="bedroomNight")
shot("Four words.", scene="night", closeup=dict(who="you", x=0.5, face="shocked"), camera="punch")
phone("It wasn't her either.", YOU, "It wasn't her either.", set_="bedroomNight", sfx=[(0.3, "stinger", -5)])
paper("So who was future you really warning you about?", "Then *who*?")
paper("If you could send yourself one text from a year in the future, what would it say? Tell me in the comments.", "What would *yours* say?")
shot("And subscribe. Because next week, we find out who future you was really afraid of.", scene="paper", end=dict(title="Part *two*?", cast=["you", "sam", "mike", "dana", "greg", "priya", "ben", "samantha"]))

sb = {
  "title": "What if everyone got a text from their future self?",
  "res": "1920x1080", "fps": 30,
  "voice": {"engine": "elevenlabs", "voice_id": "Xb7hH8MSUJpSbSDYk0k2", "stability": 0.55, "style": 0.15,  # narrator: Alice
            "cast": {"m": ["TX3LPaxmHKxFdv7VOQHJ"], "f": ["cgSgspJ2msm6clMCkdW9"]},  # Liam (male), Jessica (female)
            "espeak_voice": "en-us+m3", "wpm": 180, "pitch": 30},
  "music": "auto", "pad": 0.15,
  # cairo-draft looks + voice group (f/m); the plugin looks live in the project's scenes/cast.js
  "characters": {
    "you": {"hair": "curly", "shirt": "#8fb3e0"},
    "sam": {"hair": "ponytail", "shirt": "#1f8a8a", "voice_type": "f"},
    "samantha": {"hair": "ponytail", "jacket": "#b0123a", "shirt": "#f2f2f2", "voice_type": "f"},
    "neighbor": {"hair": "cap", "hat_color": "#e07a2a", "shirt": "#6b5a4a", "voice_type": "m"},
    "influencer": {"hair": "ponytail", "shirt": "#e84393", "voice_type": "f"},
    "dana": {"hair": "bun", "shirt": "#8a5ad6", "voice_type": "f"},
    "fiance": {"hair": "bald", "shirt": "#9a9aa6", "voice_type": "m"},
    "mike": {"hair": "afro", "shirt": "#3fb950", "voice_type": "m"},
    "boss": {"hair": "bald", "glasses": True, "jacket": "#24222c", "tie": "#d64a33", "voice_type": "m"},
    "politician": {"hair": "bald", "jacket": "#1f2d4f", "tie": "#3a7ae0", "voice_type": "m"},
    "greg": {"hair": "bald", "shirt": "#ff7a1a", "voice_type": "m"},
    "priya": {"hair": "ponytail", "shirt": "#ff8c42", "voice_type": "f"},
    "tex": {"hair": "cap", "hat_color": "#c8a46a", "shirt": "#4a6fa5", "voice_type": "m"},
    "leo": {"hair": "spiky", "shirt": "#2bb3c0", "voice_type": "m"},
    "grandma": {"hair": "bun", "glasses": True, "shirt": "#f29bb3", "voice_type": "f"},
    "rose": {"hair": "bun", "shirt": "#a0c46a", "voice_type": "f"},
    "ben": {"hair": "bald", "glasses": True, "shirt": "#8b5e3c", "voice_type": "m"},
  },
  "shots": S,
}
json.dump(sb, open("storyboard.json", "w"), indent=1)
words = sum(len(s["line"].split()) for s in S); spoken = sum(len(b["text"].split()) for s in S for b in s.get("bubbles", []))
print(len(S), "shots,", words, "narration words,", spoken, "spoken words, ~", round((words + spoken) / 160, 1), "min")
