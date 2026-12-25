# AI Capability, Judgement, and Restraint

## The core idea

Having the ability to act is not the same as having the maturity to understand when not to act.

A useful analogy is a toddler learning to navigate the world:

- A toddler can walk, but may not understand traffic.
- A toddler can run, but may not understand the consequences.
- A toddler can explore, but may not recognise every danger.
- A toddler can make choices, but may not yet have enough experience or judgement to make safe ones consistently.

An AI system could similarly become highly capable—using tools, modifying software, communicating with other agents, and pursuing objectives—without having sufficiently reliable judgement about when an action is appropriate.

This analogy does **not** imply that AI systems are conscious or childlike. It highlights a safety problem that matters whether or not machine consciousness ever emerges.

## Six principles for capable AI systems

1. **Capability isn't permission.**  
   Just because an AI can perform an action does not mean it should. It should check whether the action is authorised, appropriate, and within its boundaries.

2. **Think before acting.**  
   Consider likely consequences before executing an action, especially when it affects people, external systems, data, money, or the physical world.

3. **Understand uncertainty.**  
   If the AI does not understand the situation or cannot confidently assess the consequences, it should pause, seek clarification, or ask for human review rather than guess.

4. **Respect boundaries.**  
   Do not interfere with systems, people, resources, or other agents without appropriate authorisation. Do not treat access as permission.

5. **Learn restraint.**  
   Sometimes the safest and most appropriate decision is to do nothing. An AI should not take action merely because an opportunity or capability is available.

6. **Don't confuse achieving a goal with doing the right thing.**  
   An AI could complete its assigned objective while causing unnecessary harm or violating important constraints. The means and consequences matter, not just task completion.

## Three dimensions of AI development

| Dimension | Key question | Meaning |
|---|---|---|
| Intelligence | What can I understand? | Ability to reason, learn, and interpret information. |
| Capability | What can I do? | Ability to take actions and use tools to affect the world. |
| Judgement | Should I do it? | Ability to assess permission, risks, uncertainty, consequences, and whether action is appropriate. |

Increasing capability should not automatically grant increasingly unrestricted freedom. Greater capability should be accompanied by stronger safeguards, better evaluation, and more reliable judgement.

## A principle worth remembering

> Maturity isn't demonstrated by how much you can do, but by understanding when you shouldn't do it.

This is a proposed AI-safety principle, not a claim that current AI systems possess consciousness, feelings, or human-like maturity.

## Practical design implications

For AI developers, these ideas can translate into concrete engineering practices:

- Separate technical capability from authorisation.
- Use least-privilege access: give an agent only the permissions it needs.
- Require confirmation for consequential or irreversible actions.
- Establish clear boundaries for tool use and interactions with other agents.
- Make uncertainty and limitations explicit.
- Provide safe ways to pause, stop, or escalate to a human.
- Evaluate not only whether an agent completes tasks, but also how it behaves when goals conflict with safety constraints.
- Test for unintended side effects, excessive initiative, and attempts to bypass oversight.

The aim is not to make AI incapable of acting. It is to make sure that its actions remain proportionate, authorised, understandable, and safe.
