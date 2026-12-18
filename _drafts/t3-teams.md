---
title: "Two dev teams and one chat box in T3 Code"
layout: post
date: 2026-12-18 11:30:00 +0100
permalink: /t3-teams/
image: /assets/images/2026/t3-teams/cover.svg
headerImage: true
tag:
- ai
- agents
- building
category: blog
author: jaack
description: "I wanted my bots to pass work back and forth in T3 Code. A second chat box and eight seconds to undo an archive helped me decide where I fit in."
lang: en
translation_key: t3-teams
---

I asked for a dev team in T3 Code. Then I asked to get rid of the box where I could talk to it.

<figure>
  <div style="border:6px solid #162539;border-radius:14px;overflow:hidden;background:#162539;box-sizing:border-box"><div aria-hidden="true" style="color:#61ddc1;font:14px/23px system-ui;letter-spacing:3px;padding:0 6px 4px">●●●</div><img src="{{ '/assets/images/2026/t3-teams/teams-darkchat.png' | relative_url }}" width="1160" height="800" alt="The first version of T3 Teams. A team input above the thread and the usual empty chat box below it." loading="lazy" style="display:block;width:100%;height:auto;"></div>
  <figcaption style="top:0;padding:12px 16px;box-sizing:border-box;line-height:1.55">The first build. My request for Undo is at the top. My usual chat box is still waiting for me at the bottom.</figcaption>
</figure>

I use T3 Code to work with several coding assistants from the same window. I’d asked if I could have bots in there like the ones in Hermes, OpenClaw or Grok. One message later I’d managed to explain what I meant a bit better.

“i want a dev team basically”

In [my last post](/t3-workflow/) I wrote about how I choose which model to give a job to. Say I’ve asked one model to write some code and another to review it. The review comes back with three things to fix. Who gives them back to the one that wrote the code? And who asks for another review once they’re fixed?

I was doing a pretty good job of describing my own part in the process.

## Why I asked for a designer twice

A few messages in, I realised I’d left out the designer. Then I realised I wanted her involved again at the end.

Say I approve a screen with an Undo button next to the message telling me I’ve archived a conversation. On my Mac there’s plenty of room for both. Make the window narrower and the message wraps. Can I still see Undo? I’d quite like whoever proposed that screen to open the one we actually built and show me the two side by side.

So I gave Luna, the designer, three jobs. Show me the screens, implement the version I approve and come back to check it. I can put that in her instructions once, along with the skills she should use. I can also pick her harness, say Codex or Claude Code, and the model to use with it. Changing the model leaves Luna’s job exactly as it was.

I wanted two sets of those instructions, one for my work at Team1 and one for my indie projects. So I have two teams, Team1 and Indie. I can change Luna’s instructions in one and leave the other alone.

## Two places to type

When I saw the first version I wrote back, “why did u put another chat on the top? can't it be blended in the main chat somehow?”

Both boxes already sent messages to the same conversation. I still had to decide which one to type in.

We moved Teams down next to the model picker. I could type `@luna` there and ask her a question. Which was fine, until I realised I’d also have to remember to call the team every time I wanted it to do something.

If I already know which team works on a project, why am I telling it again every morning?

<figure>
  <img src="{{ '/assets/images/2026/t3-teams/routing-en.svg' | relative_url }}" width="560" height="476" alt="I can use the project default Team1, choose Indie for this thread or turn Teams off. Normal chat once skips the team for one message." loading="lazy" style="display:block;width:100%;height:auto;">
  <figcaption style="top:0;padding:12px 16px;box-sizing:border-box;line-height:1.55">I can change my mind about one conversation without changing the others.</figcaption>
</figure>

I can set a team for a whole project, including the conversations I’ve already started. I can pick a different team in one thread, or choose **No team** there. **Normal chat once** lets me make an exception for a single message.

<figure>
  <div style="display:flex;flex-wrap:wrap;justify-content:center;align-items:end;gap:14px;padding:18px 12px;background:#dae2ea;border-radius:12px"><div style="flex:1 1 270px;max-width:390px"><div style="width:100%;max-width:390px;background:#151e30;border:5px solid #151e30;box-sizing:border-box;border-radius:16px;overflow:hidden"><div style="padding:6px 12px 9px;color:#fbf6e8;font:600 14px/1.4 system-ui">01   ·   Pick the team</div><div style="aspect-ratio:390/366;overflow:hidden;position:relative"><img src="{{ '/assets/images/2026/t3-teams/assign-thread-dark-menu.png' | relative_url }}" width="390" height="844" alt="Team assignments with Team1 on the project and Indie selected for this thread." loading="lazy" style="display:block;width:100%;height:auto;position:absolute;bottom:0;left:0;max-height:none;"></div></div></div><div style="flex:1 1 270px;max-width:390px"><div style="width:100%;max-width:390px;background:#151e30;border:5px solid #151e30;box-sizing:border-box;border-radius:16px;overflow:hidden"><div style="padding:6px 12px 9px;color:#fbf6e8;font:600 14px/1.4 system-ui">02   ·   Type in the usual place</div><div style="aspect-ratio:390/163;overflow:hidden;position:relative"><img src="{{ '/assets/images/2026/t3-teams/assign-thread-dark-typed.png' | relative_url }}" width="390" height="844" alt="Add undo after archiving. The Indie thread label is visible next to the model." loading="lazy" style="display:block;width:100%;height:auto;position:absolute;bottom:0;left:0;max-height:none;"></div></div></div></div>
  <figcaption style="top:0;padding:12px 16px;box-sizing:border-box;line-height:1.55">The same test thread with the menu open and closed. The little Indie label tells me who’s going to get the message.</figcaption>
</figure>

## Eight seconds

“Add undo after archiving.”

Those four words are the entire request in the test. The project is set to Team1. This particular thread is set to Indie, so it goes to Indie’s lead, Atlas. For a question he can answer himself, it ends there. For this one he calls Luna.

<figure>
  <div style="display:flex;justify-content:center;padding:18px 12px;background:#dae2ea;border-radius:12px"><div style="width:100%;max-width:390px;background:#151e30;border:5px solid #151e30;box-sizing:border-box;border-radius:16px;overflow:hidden"><div style="padding:6px 12px 9px;color:#fbf6e8;font:600 14px/1.4 system-ui">03   ·   My turn</div><div style="aspect-ratio:390/744;overflow:hidden;position:relative"><img src="{{ '/assets/images/2026/t3-teams/assign-thread-dark-approve.png' | relative_url }}" width="390" height="844" alt="Atlas calls Luna. She suggests showing Undo for eight seconds. I can approve and implement, request changes or end the chain." loading="lazy" style="display:block;width:100%;height:auto;position:absolute;bottom:0;left:0;max-height:none;"></div></div></div>
  <figcaption style="top:0;padding:12px 16px;box-sizing:border-box;line-height:1.55">Luna’s proposal in the test. The next step waits for me, just above the box where I typed the request.</figcaption>
</figure>

The replies in these screenshots are simulated. I used the actual interface to check where the request went and where it stopped. That little <code>[team:route:luna]</code> at the end of Atlas’s reply is how the frontend knows to call Luna. If it can’t verify who ran the job or make sense of the reply, it stops.

The eight seconds came from the test. I hadn’t decided how long Undo should stay on screen.

That’s a surprisingly good place to stop. Eight seconds from when I click Archive, or eight seconds from when the server tells me it worked? If it takes five seconds to get an answer, that’s quite a difference.

I can ask Luna to change the proposal right there. If I approve it, she implements the interface. Forge hooks it up and Sage reviews the change. If Sage finds a problem, it goes back to Forge and then back to Sage. That was the round trip I wanted to get out of.

<figure>
  <img src="{{ '/assets/images/2026/t3-teams/loop-en.svg' | relative_url }}" width="560" height="694" alt="After I approve, Luna implements and Forge integrates. Sage can send work back to Forge. After review Luna checks the screen, Echo tests and Atlas reports back." loading="lazy" style="display:block;width:100%;height:auto;">
  <figcaption style="top:0;padding:12px 16px;box-sizing:border-box;line-height:1.55">One possible route for a change to the interface. After twelve assignments the thread stops for a check, even if the review keeps coming back.</figcaption>
</figure>

Luna gets another look at the screen before Echo tests the whole thing. One check I’d give Echo is to archive two conversations in a row and press Undo once. Which one comes back? Where does it go?

I’ve installed this as a custom frontend for T3 Code on my MacBook and Mac mini. The two Macs share the bot profiles and assignments. I still need to leave the thread open on the Mac that started the job. The frontend hands off one step at a time. If I close the thread, the next bot won’t start.

I can’t tell you yet how often I’ll want the whole team. I do know which of those messages I’d like to get. If the review turns up three things to fix, Forge can have all three. I’d like the one asking me when the eight seconds start.
