#!/usr/bin/env python3
"""gloam-H1 "Survive the Night" - the complete gamebook text (format H).
Sections are written by label in story order; build_json() gives them shuffled numbers (section 1 fixed), so reading
straight through does not spoil the paths. Canon-checked against TheHush/film_kit/CANON.md (see script.md).
Every trick in the book comes from a film: mirror (Film 47), follow my blinks (48), snowman (49), lamp lure (50),
morning (51), tunnel (52), the door (53)."""

# label: (title-less section) {"img": still key or None, "alt", "p": [paras], "c": [(choice text, to_label)], "end": ending line}
S = {}
def sec(label, p, c=(), img=None, alt=None, end=None, spots=None):
    S[label] = {"p": p, "c": list(c), "img": img, "alt": alt, "end": end, "spots": spots or {}}

sec("start", [
 "You open your eyes. You are on a train.",
 "It is night. Not a normal night. Outside the window, the sky is black, and there are no stars. The train rocks and rattles. Clack-clack. Clack-clack.",
 "Down the long, dark aisle, something is walking toward you. Tick, tick, tick.",
 "It is a bird. A small brass bird, gold like an old clock, in a blue coat and a blue cap. One of his eyes is white. The other eye is a red lamp. It blinks. On his back, a big brass key turns and turns.",
 "\"Ticket?\" says the bird. His voice is fast and bright.",
 "You look in your pockets. No ticket.",
 "\"No ticket. Fine. Nobody gets left in the dark. Not on my train.\" He taps his cap. \"I'm Rook. Conductor. This is the last train in Gloamrun. Sit down. Hold the bar.\"",
 "Under your seat there is a small box. In the box there is a little hand lamp, warm and yellow.",
 ], [("Take the little lamp.", "take_lamp"), ("Leave it. Ask Rook a question.", "ask")],
 img="aisle", alt="Rook walks toward you down the long, dark aisle of the train.")

sec("take_lamp", [
 "You pick up the little lamp. It is warm in your hands.",
 "Rook sees it. His key stops for one tick. \"Oh. You found that.\"",
 "\"Is it yours?\" you ask.",
 "\"It's the train's. Now it's yours. Keep it.\" He points at his red eye. \"My lamp blinks. Clockwork. I can't stop it. That little one does not blink. It's small. It only lights one window. But it does not blink.\"",
 "He says it like it is very important. You put the lamp in your pocket.",
 "**Remember: you have the little lamp.**",
 "Then the lights at the far end of the car go out. One. Then the next. Then the next.",
 ], [("Look out of the window.", "window"), ("Stay in your seat and hold the bar.", "seat")])

sec("ask", [
 "\"Why is it so dark?\" you ask.",
 "Rook sits on the seat across from you. His key turns a little faster.",
 "\"In Gloamrun, the nights last for years. And the night has a face. We call it the Hush.\"",
 "\"What is it?\"",
 "\"Big. Quiet. It eats light. It eats sound. When it walks by, the lamps go out, and the music stops.\"",
 "\"Why does it do that?\"",
 "Rook looks at the dark window for a long time. \"I don't know. I won't make it up. Nobody knows.\"",
 "Then the lights at the far end of the car go out. One. Then the next. Then the next.",
 "Rook jumps up. \"Okay. Fun talk. Talk later.\"",
 ], [("Look out of the window.", "window"), ("Follow Rook to the back of the train.", "back")])

sec("window", [
 "You press your face to the cold glass.",
 "Far away, on a hill, there is a little town. Its windows are warm and yellow. You can see a bell tower.",
 "Then the lights of the town start to go out. Not all at once. One by one, from the edge, like someone is eating them.",
 "Something is standing behind the town. It is taller than the bell tower. It is black, like smoke. At the top there is a face, white like bone, with dark, slanted eyes. One long finger is at its mouth. *Shhh.*",
 "The last light in the town goes out.",
 ], [("Call Rook. Tell him now.", "tell"), ("Keep watching. Do not look away.", "watch_alone")],
 img="town", alt="The Hush stands over a dark little town at night. Far below, little Rook rides the train.")

sec("tell", [
 "\"Rook! There is something on the hill!\"",
 "Rook runs to the window. He looks. His key goes tick-tick-tick, very fast.",
 "\"Yep. That's it. That's the Hush.\" He tries to smile. \"Big, isn't it? Big and rude. It never buys a ticket.\"",
 "Then he looks at you, and his voice is serious.",
 "\"Listen. I have a job for you. You watch that window. If it moves, you tell me. Can you do that?\"",
 "You nod.",
 "\"Good. Passengers who help get the best seats.\" He points at your seat. \"That one. It's the best one.\"",
 ], [("Go on.", "rule_test")])

sec("watch_alone", [
 "You do not call Rook. You just watch.",
 "The Hush is far away. It does not move. Not one bit.",
 "Your eyes get dry. You blink.",
 "THUMP.",
 "The sound is low and deep. You feel it in your seat. When you open your eyes, the Hush is closer. It is at the bottom of the hill now.",
 "You blink again. You cannot help it.",
 "THUMP.",
 "Closer. It is next to the track.",
 "You try very hard not to blink. Your eyes hurt. You blink.",
 "THUMP.",
 "And now the white face is right outside your window. Its big eyes look in at you. Its finger is at its mouth.",
 "Behind you, a small voice: \"Hey. Passenger. Quick question.\" It is Rook. \"How many steps did it take?\"",
 ], [("Two steps.", "count_wrong"), ("Three steps.", "count_right"), ("Four steps.", "count_wrong")],
 img="face", alt="The white face of the Hush, with one long finger at its mouth.")

sec("count_right", [
 "\"Three,\" you say.",
 "\"Three. Good. You count like a conductor.\" Rook does not take his eye off the window. \"Now you know how it works. It steps when you blink. It steps when my lamp blinks. Every blink, one step.\"",
 "\"So we just... don't blink?\"",
 "\"You try it. I've been trying for years.\"",
 "The Hush is very close. Its face fills the whole window. You want to scream.",
 ], [("Scream.", "scream"), ("Stay very still. Stay very quiet.", "still")])

sec("count_wrong", [
 "\"Um...\" you say.",
 "\"Three,\" says Rook. \"It was three. I counted for you. Next time you count for me.\" He does not take his eye off the window. \"Every blink, one step. Remember that.\"",
 "The Hush is very close. Its face fills the whole window. You want to scream.",
 ], [("Scream.", "scream"), ("Stay very still. Stay very quiet.", "still")])

sec("scream", [
 "You open your mouth and scream as loud as you can.",
 "There is no sound.",
 "Nothing. Not your scream. Not the train. Not the clack-clack of the wheels. The Hush eats sound, and it has eaten yours. The whole car is silent, like the inside of a snowball.",
 "In the silence, Rook's red eye blinks.",
 "THUMP.",
 "Somehow you can still hear that. Its footsteps are the only sound it lets you keep.",
 "Rook grabs your sleeve with his wing. He turns his lamp up bright, bright red, and points it at the window. The Hush stops. It does not move in the light.",
 "Slowly, the sound comes back. Clack-clack. Clack-clack.",
 "\"Okay,\" Rook says. \"Screaming. Not great. Very normal. But not great.\"",
 ], [("Go on.", "rule_test")])

sec("still", [
 "You do not scream. You do not move. You hold the bar so hard your hands hurt.",
 "Rook comes to your side without a sound. He leans close. His voice is very small.",
 "\"...Don't move.\"",
 "You don't move.",
 "Rook lifts his head. His red lamp eye gets brighter and brighter, and he points it at the window. The light falls on the white face.",
 "The Hush stops. It stays very still, like a picture.",
 "Rook lets out a long breath. His key is spinning very fast. \"Good. You're a natural.\" Then, a little louder, to the window: \"Hmph. Rude face.\"",
 "His key goes tick-tick-tick.",
 ], [("Go on.", "rule_test")],
 img="eye", alt="Close up: Rook's face glows red and gold. His blue cap and his round eye fill the picture.")

sec("seat", [
 "You hold the bar and stay in your seat. Rook runs to the back of the train. \"Stay there! Hold the bar!\"",
 "Now you are alone in the car.",
 "The windows are black. You can hear the wheels. Clack-clack. And far away, at the back of the train, you can hear Rook's key. Tick, tick, tick. It is getting faster.",
 "Then there is another sound. Low and deep. THUMP.",
 "Your seat shakes a little. Something very big just took one step.",
 "Rook runs back down the aisle. \"Change of plan. You're helping.\"",
 ], [("Go with him.", "rule_test")])

sec("back", [
 "\"Passengers stay in their seats,\" says Rook.",
 "You follow him anyway.",
 "He sighs. \"Fine. Stay behind me. Right behind me.\"",
 "You walk to the back of the train. The last car is full of bags and boxes. All of its lamps are out. It is very cold.",
 "At the end of the car there is a small round window. Something white is in the window. A face. Two dark eyes. A long finger at its mouth.",
 "Rook stops so fast that you walk into his back. His key goes tick-tick-tick.",
 "\"...Okay. Okay. Nobody blink.\"",
 ], [("Go on.", "rule_test")])

sec("rule_test", [
 "Rook stands between you and the window. His lamp is pointed at the Hush. The Hush is not moving.",
 "\"Quick test,\" Rook says. \"Life or death. No pressure. When does the Hush take a step?\"",
 ], [("When your lamp is bright.", "rule_wrong"), ("When your lamp blinks.", "rule_right")],
 img="key", alt="Rook stands with his back to you. He looks out of the train windows at the snowy night.")

sec("rule_wrong", [
 "\"When your lamp is bright?\" you say.",
 "\"No! Look.\"",
 "His red eye shines on the window. The Hush does not move. Then his eye blinks. Just for a moment, the car is dark.",
 "THUMP.",
 "When the light comes back, the Hush is closer. Much closer.",
 "\"Bright lamp, it stays. Blink, it steps,\" says Rook. \"That one was my fault. I blinked to show you. Bad idea. Very bad idea.\"",
 "The train starts to slow down. The brakes scream.",
 "\"Oh no. Not now. Not NOW.\"",
 ], [("Go on.", "close")])

sec("rule_right", [
 "\"When your lamp blinks,\" you say.",
 "\"Yes! When it's dark, it steps. When we look at it, it stays. That's the rule. The only rule we've got.\"",
 "He taps his red eye. \"Problem is, I blink. Clockwork. So we keep moving. A moving light never goes out.\"",
 "Then the brakes scream. The train is slowing down.",
 "Rook's key spins. \"No, no, no. We do not stop. Stopping is the worst thing. Why are we stopping?\"",
 ], [("Go on.", "stop")])

sec("stop", [
 "The train stops.",
 "You and Rook look out. There is snow on the track. A lot of snow. A tall pole stands by the track, and dark trees stand all around.",
 "And up on the white hill, very still, is the Hush. Watching.",
 "\"Snow,\" says Rook. \"I need one minute to clear it. One minute.\" He looks at the hill. \"One minute is a long time. My lamp will blink. A lot.\"",
 "He walks up and down. His key spins. Then he looks at you.",
 "\"You're the passenger. You get to choose. What's the plan?\"",
 ], [("\"Something must watch it. Something that never blinks.\"", "snowman"),
     ("\"There's a mirror in the washroom. Let it look at itself.\"", "mirror"),
     ("\"Take your lamp away from the train. Make it follow you.\"", "lure"),
     ("\"Turn off every light. We hide.\"", "hide")],
 img="snowtrack", alt="Rook stands next to a pole by the snowy track. Dark trees stand all around.")

sec("snowman", [
 "\"Something that never blinks...\" Rook looks at the snow. He looks at you. His eye gets very bright. \"Oh, I like you.\"",
 "You jump down into the snow. It is cold and deep. You roll a big ball. Rook rolls a smaller one. He pushes with his whole body, because he has wings, not hands.",
 "You put the small ball on the big ball. Rook finds two black stones. Eyes. You find a stick. A nose.",
 "Then you turn the snowman so it faces the hill.",
 "The snowman looks at the Hush. The snowman never blinks. Snowmen can't.",
 "The Hush does not move.",
 "\"My friend never blinks,\" says Rook, and he pats the snowman. \"Best passenger I ever had. No offense.\"",
 ], [("Go on.", "snowman_watch")],
 img="snowman", alt="Rook stands close to the round white snowman. The snowman has a long stick nose.")

sec("snowman_watch", [
 "Rook runs to the front of the train and starts to push the snow off the track.",
 "\"You! Watch it for me!\" he calls. \"Just in case!\"",
 "So you stand next to the snowman, and you both watch the Hush.",
 "The wind blows. The snow flies into your eyes. You blink.",
 "But nothing happens. No THUMP. The snowman is still looking. The Hush is still being looked at. It cannot move.",
 "You grin at the snowman. The snowman does not grin back. It is very busy.",
 "\"Clear!\" shouts Rook. \"All aboard! Full steam!\"",
 "You climb back on. The train starts to move. Out of the back window you see the snowman on the hill, still watching. It gets smaller and smaller. It does its job until you cannot see it any more.",
 ], [("Go on.", "go")])

sec("mirror", [
 "You run to the washroom. There is a big round mirror on the wall. You pull it off.",
 "Rook opens the window. Cold air comes in. You hold the mirror up so that it faces the hill.",
 "The Hush sees the mirror. In the mirror, it sees a white face, with dark eyes and a long finger. It sees itself.",
 "It stops. It looks at itself, and it does not move.",
 "\"It sees itself,\" Rook whispers. \"It can't step. Ha! It's looking at the only thing in Gloamrun bigger and scarier than it!\"",
 "He jumps down and starts to clear the snow.",
 "You hold the mirror. Your arms start to hurt. The mirror is heavy. Then the train shakes, and the mirror starts to slip out of your hands.",
 ], [("Let go of the bar. Catch the mirror with both hands.", "mirror_catch"), ("Grab the bar. Let the mirror fall.", "mirror_fall")],
 img="mirror", alt="The pale face of the Hush is seen in a round mirror.")

sec("mirror_catch", [
 "You let go of the bar and catch the mirror with both hands. You almost fall. But you hold it up.",
 "The Hush is still looking at itself. It never moved.",
 "\"Clear!\" shouts Rook. He jumps back on. \"All aboard! Full steam!\"",
 "The train moves. You keep the mirror at the window as long as you can. When the hill is gone, you put it down. Your arms are shaking.",
 "Rook looks at you. \"You let go of the bar.\"",
 "\"Yes.\"",
 "\"I always say hold the bar.\" He thinks about it. \"That was a good time not to. Don't tell anyone I said that.\"",
 ], [("Go on.", "go")])

sec("mirror_fall", [
 "You grab the bar. The mirror falls out of the window and lands in the snow, face down.",
 "Now the Hush cannot see itself. And Rook's lamp is blinking as he digs.",
 "THUMP. THUMP.",
 "\"Clear!\" Rook shouts. He jumps on, and the train starts to move. But the Hush is close now, very close, right next to the last car.",
 "\"It's okay,\" Rook says. \"It's okay. Mirrors are heavy. And slippery. And it's snowing. It's okay.\" His key does not believe him. It spins and spins.",
 ], [("Go on.", "close")])

sec("lure", [
 "Rook looks at you for a long moment.",
 "\"That's a good plan,\" he says. \"I hate it. It's a good plan.\"",
 "He gives you his ticket punch. \"Hold this. It's very important. It isn't. But hold it. Stay on the train. Hold the bar. Don't follow me. I mean it.\"",
 "Then he jumps down into the snow. He walks away from the train, toward the dark trees, and he lets his red lamp blink. On, off. On, off. On purpose.",
 "THUMP. THUMP. The Hush steps. But it does not step toward the train. It steps toward the blinking light.",
 "\"Not the train,\" says Rook to the night. \"Follow my lamp.\"",
 "His little red light goes far, far away, into the trees. The big black shape goes after it.",
 "Then you cannot see either of them.",
 ], [("Wait on the train, like he said.", "wait_rook"), ("Jump down and go after him.", "after")],
 img="lamp", alt="Rook stands at the open train door. Outside, the snow is dark. He is ready to go.")

sec("wait_rook", [
 "You wait.",
 "You hold the bar with one hand and Rook's ticket punch with the other. You wait for a long time. It is very quiet. You cannot see his light at all.",
 "You think: what if he does not come back?",
 "Then, far away in the trees, a tiny red light. It is moving fast. It is getting bigger. Tick-tick-tick-tick-tick. Rook comes running out of the dark, as fast as his little brass legs can go. He jumps on the train, pushes the snow off the track with both wings, and pulls the big lever.",
 "\"Full steam!\"",
 "The train moves. Rook falls into the seat next to you. He takes his ticket punch back.",
 "\"It follows lamps,\" he says. \"Not me. Just the lamp. Lucky me.\" He looks at you. \"You stayed.\"",
 "\"You said stay.\"",
 "\"People don't always.\" His key slows down, a little. \"Thank you.\"",
 ], [("Go on.", "go")],
 img="lake", alt="The Hush walks far away across the snow, after Rook's blinking lamp.")

sec("after", [
 "You jump down into the snow and run after the red light.",
 "It is so dark. The snow is deep. The trees are black. You cannot see the train behind you any more.",
 "Then the red light turns around. Rook runs to you. His key is spinning so fast it whistles.",
 "\"WHAT are you DOING? Passengers STAY! That's the whole JOB of a passenger!\"",
 "Then he sees your face. You are cold and scared. His voice gets small. \"...You came to help. I know. Thank you. Now RUN.\"",
 "You both run back to the train. But Rook's lamp blinks as he runs. THUMP. THUMP. THUMP. Behind you, the Hush follows the light.",
 "You jump on. Rook pulls the lever. The train moves. But the Hush is right next to the last car.",
 ], [("Go on.", "close")])

sec("hide", [
 "\"Turn off every light,\" you say. \"It can't find us in the dark.\"",
 "Rook stops. \"In the dark, it steps.\"",
 "\"But it won't see us.\"",
 "Rook does not like it. But he is the conductor, and you are the passenger, and you asked. He turns the lamps off, one by one. Then he turns his own eye down, down, down, until it is just a tiny red dot.",
 "Now it is completely dark.",
 "THUMP.",
 "THUMP.",
 "THUMP.",
 "The footsteps do not stop. In the dark, nothing is looking at the Hush. So it walks, and walks, and walks.",
 ], [("Turn on the lights again. Now!", "close"), ("Stay hidden in the dark. Wait.", "end_restart")])

sec("close", [
 "The Hush is right next to the train. You can see its black smoke out of every window on one side. Small pale eyes open in the smoke, one by one, and look in.",
 "The train is moving, but it is slow. It is going up a hill, and the train is heavy.",
 "\"Too slow,\" says Rook. \"We're too slow.\" He looks at the back of the train. At the last car, the one full of bags and boxes.",
 "\"That car is heavy. Without it, we're fast.\" He goes to the big pin between the cars. \"Passengers first. Cars are just cars.\"",
 "But his key is turning slowly now. It is not fear. It is something else.",
 ], [("Help him pull the pin.", "end_longway"),
     ("\"Wait! One more idea. Turn on every lamp on the train!\"", "lamps_all")],
 img="smoke", alt="Black smoke full of small pale eyes is right next to the train.")

sec("lamps_all", [
 "\"Every lamp!\" you shout. \"All of them! At once!\"",
 "Rook looks at you. Then he runs. He hits switch after switch. You help. Lamps come on in every car, bright and yellow. Light pours out of every window and onto the snow.",
 "The Hush is in the light now. All of it. From every window, something is looking at it.",
 "It stops.",
 "It stands very still on the snow, and the train pulls away from it. Slowly. Then faster. Then fast.",
 "\"Every lamp,\" Rook says. \"Every lamp at once. Why did I never...\" He shakes his head. \"Because it uses a lot of oil. That's why. Worth it.\"",
 "The last car is still with you. All of it.",
 ], [("Go on.", "go")])

sec("go", [
 "The train runs on through the snow. Clack-clack. Clack-clack.",
 "Far behind you, the Hush is walking again. It is slow. But it does not stop. It never stops.",
 "\"It always comes back,\" says Rook. \"I won't tell you it doesn't. It does.\"",
 "Ahead, the track goes two ways. To the left, there is a small tunnel in the side of a mountain. To the right, the track goes the long way, around a big frozen lake.",
 "\"The tunnel is short,\" Rook says. \"It's too big for our tunnel. It can't follow us in. But it's dark in there. Really dark.\"",
 "\"And the lake?\"",
 "\"The lake is long. Very long. And no tunnel. But...\" He looks at the sky. It is not black any more. It is a very, very dark blue. \"...but maybe, if we're lucky, the long way is long enough.\"",
 ], [("Take the tunnel.", "tunnel"), ("Take the long way around the lake.", "lake")],
 img="tunnel", alt="The white face of the Hush at a small tunnel. It is too big to go in.")

sec("tunnel", [
 "The train goes into the tunnel. Behind you, the Hush stops at the opening. It is too big. Its long finger stays at its mouth. It watches you go.",
 "Then it is dark. Completely dark. Only Rook's red eye blinks. On, off. On, off.",
 "But nothing steps. Nothing can follow you here.",
 "Rook sits down next to you. It is quiet. Just the wheels, and his key. Tick, tick, tick. For the first time tonight, it is slow.",
 "\"Can I ask you something?\" you say.",
 ], [("\"Were you scared back there?\"", "scared"), ("\"Where is this train going?\"", "where")])

sec("scared", [
 "\"Were you scared back there?\"",
 "Rook lifts his beak. He looks away. \"Hmph. Too slow.\"",
 "Then, behind him, his key turns. Click-click-click. Very fast. Three times. His cap shakes three little shakes.",
 "He puts one wing on the key, to make it stop. He looks at you out of the side of his eye.",
 "\"...Not a word.\"",
 "You don't say a word. But you smile, and he sees it, and he looks away again, fast.",
 "Rook does not tell lies. He makes jokes. But his key always tells the truth.",
 ], [("Go on.", "arrive")])

sec("where", [
 "\"Where is this train going?\"",
 "\"From light to light,\" says Rook. \"Every town with a lamp still on. We pick people up. We take them to the next light. Then the next.\"",
 "\"Are there other trains?\"",
 "Rook is quiet for a while.",
 "\"I look,\" he says. \"Every night, I look. I blink my lamp at the dark, and I look for a light that blinks back.\" He taps his red eye. \"Haven't found one. Yet.\"",
 "He says yet like it is the most important word.",
 ], [("Go on.", "arrive")])

sec("arrive", [
 "The train comes out of the tunnel. And there it is: a little station with every lamp on. Warm yellow light on the snow. A bell. A clock. People with blankets, waving.",
 "\"Next light!\" calls Rook. \"Everybody off! Mind the gap! Mind the snow! Mind everything!\"",
 "The passengers climb down. They are safe. You are safe.",
 "Rook stands at the door and counts them, one by one. He counts you too. \"All here. Nobody left in the dark.\"",
 "You step down onto the platform. Then you stop.",
 ], [("Look back at the last window of the train.", "end_door"), ("Climb back on. Ride with Rook a little longer.", "ride_on")])

sec("ride_on", [
 "You climb back on.",
 "Rook looks at you. \"This is your stop.\"",
 "\"I know.\"",
 "\"The next stop is far. Very far. It's the long way, around the lake.\"",
 "\"I know.\"",
 "His key does a happy little spin. He tries to hide it. \"Hmph. Fine. Passengers who help get the best seats.\"",
 "The train leaves the warm station. It goes back out into the dark, onto the long track around the frozen lake.",
 ], [("Go on.", "lake")])

sec("lake", [
 "The train runs along the big frozen lake. The ice is gray. The sky is a very dark blue.",
 "And the Hush is walking beside you, out on the ice. Very far away. But it is keeping up.",
 "Rook stands at the window with his lamp. His eye is very bright. Every time it blinks, the Hush takes a step. THUMP. A little closer. THUMP. A little closer.",
 "\"Look at the sky,\" says Rook. At the edge of the world, the dark blue is getting a little bit lighter. \"Sun's up soon. Hold on. Just hold on.\"",
 "THUMP. Now the Hush is right outside your window. Its face looks in. Its finger is at its mouth.",
 "Then Rook's lamp starts to flicker. On, off, on, off. It is tired. It is so tired.",
 ], [("If you have the little lamp, shine it at the window.", "shine"), ("If you do not have it, look at the Hush and do not blink.", "stare")],
 img="sunsoon", alt="Rook at the window. He says: Sun's up soon. Hold on.")

sec("shine", [
 "You take the little lamp out of your pocket. It is still warm. You hold it up to the window.",
 "It is small. It only lights one window. But it lights this one. Its warm yellow light falls on the white face, and it does not blink. Not once.",
 "The Hush stops.",
 "Next to you, Rook's lamp blinks and blinks, and it does not matter. Your little light holds the Hush very still.",
 "\"It does not blink,\" Rook whispers. \"Told you it was important.\"",
 ], [("Hold it there.", "end_morning")])

sec("stare", [
 "You have no lamp. You only have your eyes.",
 "So you look at the Hush. You look right into its big dark eyes. And you do not blink.",
 "**Try it now, for real.** Look at the dot below. Count to ten, slowly, and do not blink.",
 "- - - - - - - - ( o ) - - - - - - - -",
 "Did you blink?",
 ], [("I blinked.", "stare_blink"), ("I did not blink! Not once!", "end_morning")])

sec("stare_blink", [
 "You blinked. Everybody blinks.",
 "THUMP.",
 "The Hush is closer. Its face almost touches the glass. Rook stands next to you, and his lamp is flickering, and his key is spinning so fast it hums.",
 "\"Again,\" he says. \"Try again. With me. We look together. One, two, three...\"",
 "You look at the Hush together. You and Rook. A boy or a girl or whoever you are, and a little brass bird. Neither of you blinks. Your eyes burn.",
 "**Try it again now.** Look at the dot. Count to ten. Do not blink.",
 "- - - - - - - - ( o ) - - - - - - - -",
 ], [("This time I did it.", "end_morning"), ("I blinked again.", "end_longway2")])

sec("end_morning", [
 "Then the sun comes up.",
 "It comes over the edge of the frozen lake, gold and pink and very, very bright. The light runs across the ice like water. It reaches the train. It reaches the window. It reaches the white face of the Hush.",
 "The Hush does not run. It does not get angry. It just sinks. Slowly, it goes down into the snow, like a big black stone going down into a lake. Soon only its face is left. Its eyes look at you. Then it is gone.",
 "\"It sinks in the sun,\" says Rook quietly. \"Not gone. It will be back. It always comes back. But not today.\"",
 "Then he does something you have never seen him do. He opens his wings, and he flies. Just a little. Just to the top of the window, where the light is warm, and back down again.",
 "\"Light,\" he says. \"With light, I can fly. Don't make it a big thing.\"",
 "Far out over the lake, a huge shadow moves across the snow. Something very big is swimming in the morning sky. Rook waves at it. \"Old friend.\"",
 "Then he turns to you. He lifts his beak. \"Hmph. Too slow,\" he says to the place where the Hush was.",
 "His key goes click-click-click, very fast. He puts his wing on it. He looks at you out of the side of his eye.",
 "\"...Not a word.\"",
 "You don't say a word. You just watch the sun with him.",
 ], end="THE END. You survived the night - and you saw the morning. This is the best ending. Can you find all five?",
 img="sunrise", alt="Morning light. Only the white face of the Hush is left, low in the snow next to the train.",
 spots={6: ("longback", "Big shadows swim across the morning snow next to the track."), 9: ("hmph", "Rook lifts his beak: Hmph. Too slow.")})

sec("end_door", [
 "You turn around and look back at the train.",
 "Every window is yellow and warm. Every window but one. The last window of the last car is dark.",
 "In the dark window, something opens. An eye. Big and pale and slanted. It looks at you.",
 "Then it closes.",
 "Rook is next to you. He saw it too. He does not say it was nothing. Rook does not tell lies.",
 "\"...Tomorrow,\" he whispers. \"It knows our door.\"",
 "He puts his wing on your shoulder. \"So we'll be ready. Same time tomorrow? Best seat's yours.\"",
 ], end="THE END - for tonight. You are safe. But the Hush remembers your face. Night Two is coming...",
 img="door", alt="A big pale eye in the dark window of the train door.")

sec("end_longway", [
 "You and Rook pull the pin together. It is stiff and cold. Then - clunk - it comes out.",
 "The last car rolls away from the train. It gets smaller and smaller behind you, alone on the dark track.",
 "Without it, the train is fast. It flies up the hill. The Hush cannot keep up.",
 "You look back. The Hush walks right past the lost car. It does not even look at it. It never wanted the car. It wanted the people.",
 "Rook watches the car until it is gone. \"Passengers first,\" he says. \"Cars are just cars.\"",
 "Then he sits down. He is quiet for a long time, and his key turns very, very slowly.",
 "Later, at the next station, everyone gets off safe. Every passenger. Nobody was left in the dark. Only the car.",
 ], end="THE END: The Long Way. Everyone is safe, but the last car is lost. Can you save the whole train? Go back to 1 and try again.")

sec("end_longway2", [
 "You blink. Rook blinks. Everybody blinks. You are only people, and one little clockwork bird.",
 "THUMP.",
 "Rook pulls you away from the window. \"New plan. Old plan. Run!\"",
 "He pulls the lever all the way. The train goes faster and faster along the lake, as fast as it can, so fast the windows rattle. A moving light never goes out.",
 "The Hush walks. The train runs. And for the rest of the night, it is just like that. It never gets you. You never get away.",
 "When you get to the next station, it is still night. In Gloamrun, it is almost always night.",
 "\"We made it,\" Rook says. \"We always make it. One more night.\" He tries to smile. \"Same time tomorrow?\"",
 ], end="THE END: One More Night. You are safe, but the sun did not come. The morning is out there. Go back to 1 and find it.")

sec("end_restart", [
 "You stay hidden in the dark. You wait.",
 "THUMP.",
 "THUMP.",
 "Then nothing. No sound at all. Not the wheels. Not Rook's key. Not your own breath. It is so quiet and so dark that you cannot tell if your eyes are open or closed.",
 "Something very big is standing very close to you. You can feel it. Its finger is at its mouth. *Shhh.*",
 "And then...",
 "You open your eyes. You are on a train. It is night.",
 "Down the long, dark aisle, a small brass bird is walking toward you. Tick, tick, tick.",
 "\"Ticket?\"",
 "The night has started again. In Gloamrun, the dark is when it walks. Next time, keep a light on.",
 ], end="THE END? Not yet. Go back to 1 and start the night again.")

ORDER = list(S.keys())
