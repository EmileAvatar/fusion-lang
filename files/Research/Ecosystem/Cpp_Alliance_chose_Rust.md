Youtube: https://www.youtube.com/watch?v=kc_kJp3O0Og
Title: The President of the C++ Alliance Just Chose Rust. Not for Safety.


--- quetions: Explain why C++ library management is difficult

C++ library management is difficult mainly because it takes more work to find, install, build, and keep libraries working across different systems.

In the video’s small test, Rust added the needed libraries with two commands and ran the program in about 20 seconds. The C++ version used VCPKG, required a build file and configuration, then compiled OpenSSL from scratch twice. That test took 2 minutes and 14 seconds. 

That extra setup becomes harder as projects grow. A project with 50 libraries across three operating systems needs consistent ways to obtain dependencies and build them. The video says developers named library management as their biggest pain point in a 2024 survey. 

The video also describes a broader ecosystem problem: sharing C++ libraries can be painful, so authors may try to put features into the language standard instead. But standard features are difficult to change once adopted, and networking still had not made it into standard C++ in the account given by the video. 

So the issue is not that C++ cannot use libraries. It is that the workflow for discovering, installing, configuring, and maintaining them is less straightforward. The video argues that C++ needs easier open-source library tooling, rather than waiting for every useful component to enter the standard.




--- transcript

 The president of the C++ Alliance had a big new project to build. [music] This is the nonprofit that pays full-time engineers to work on C++ compilers. And its president wrote the most starred library in the whole Boost [music] collection. If anyone was going to pick C++, it was this person. The project is in Rust. And the reason isn't the one you'd expect. [music] Quote, borrow checkers and memory safety had nothing to do with that choice.

50 days [music] later, there were 210,000 lines of Rust. The real reason is something C++ [music] developers have been asking for survey after survey. [music] But there's a catch hiding in all that code, and the project published it itself. The president [music] is Vinnie Falco, and that library is Boost Beast. The article came out on the 30th of November [music] under the title, C++

needs to catch up, and [music] fast. It isn't written by a hater. I love this language, it says. [music] The project is called Runville, a set of tools for running AI prompts. >> [music] >> We didn't take the numbers on trust. We downloaded the code, went back to the 16th of September and counted. 1,321 commits, 210,000 lines. It checks out. [music]

So why Rust? Because the parts already existed. Take the protocol that lets AI tools talk to each other. It has official libraries for 10 languages, including PHP, [music] Ruby, and Kotlin. There isn't one for C++. In Rust, adding it took one line. We tried [music] a tiny version ourselves. Fetch a page over a secure connection and read one value out of it. [music] In Rust, that's two commands to

add the libraries, and then you run it. From an empty project to the answer, 20 [music] seconds. The same program works in C++ too. We used VCPKG, Microsoft's [music] package manager. First, you install it, then you write a build file, tell that file where the package manager lives, and wait while it compiles [music] OpenSSL from scratch, twice. 2 minutes and 14 seconds. That's not a

disaster. Now do it for 50 libraries on three operating systems. And this isn't one person's complaint. >> [music] >> In 2024, the C++ Foundation asked more than 1,200 developers what hurts. The top answer wasn't memory bugs, it was managing libraries. 45% [music] called it a major pain. For out-of-bounds bugs, the classic security hole, it was 20%.

In 2025 and again in 2026, [music] the number one theme in the written answers was the same. Give C++ [music] something like Cargo, Rust's package manager. So why doesn't it exist? [music] The article blames a side effect. Sharing a C++ library is so painful that authors [music] try to get their code into the language standard instead, because everyone gets the standard [music] for free. But once something is in there, it's

almost impossible to fix. The regex library went in back in 2011. [music] It's still famously slow. Networking never even made it in. The first proposal is from 2005. 20 years later, the committee [music] withdrew its draft. To this day, standard C++ can't open a network connection on its own. Then, [music] this October, the next version of C++ went to an international approval vote. [music] Every version

since 2011 had passed unanimously. This one failed for the first time in the language's history. >> [music] >> 13 countries for, nine against, 12 abstaining. of the objections were about a single [music] feature called contracts. And back in July, Falco had co-written a paper asking countries to vote no. >> [music] >> It called that the alliance's position. When the vote came though, the alliance itself abstained. The committee has

since reworked the draft, [music] and a second vote is planned. Now, the catch. [music] 210,000 lines in 50 days is more than 4,000 lines a day, and almost all of it was committed by one person. >> [music] >> Nobody types that fast. Nobody did. AI agents wrote it. The project has a public report on how it works, and the title gives it away. How Runville ships [music] tens of

thousands of lines a day without reading them. People review the plan and the tests. Automated checks [music] guard the structure. Then comes one short sentence. Nobody reads the implementation. [music] That changes the story. Here's how we read it. This isn't really a C++ [music] expert falling in love with Rust. It's a C++ expert handing the job to a machine and picking the language with the most parts on the shelf. A machine

doesn't care how elegant your language is. >> [music] >> It needs libraries it can grab and a compiler that says no. Even the article is part of it. [music] The blog is called My Very Best AI Slop, and that's not just a joke. When a reader complained about the long sentences, [music] Falco answered, you need to talk to Gemini. Reddit's C++ community took the post down [music] because it bans AI generated content.

By then, the argument underneath was already huge. So, is the article right? [music] Not everyone buys it. One reader looked at the main project and saw only 10 dependencies, [music] nothing that C++ doesn't also have. Yes, C++ takes more work, the The [music] said, but you do it once. Falco replied with links to eight repositories where the rest of the code lives. And easy has a price. [music] Remember our tiny test?

The C++ version pulled in five libraries. The Rust version pulled in 108 packages. [music] Each one is code from someone you've probably never met. >> [music] >> In August, that went wrong. Attackers got into the account behind RayRef, a package with hundreds of millions of downloads, [music] and published a version that pulled in malware. It was online for 86 minutes. [music] Runville was using array ref that day.

Its lock file held it on the older clean version. And [music] nobody is burying C++ yet. The same article says it still owns bare metal, low [music] latency trading, game engines, and the code that runs AI on graphics [music] cards. So C++ didn't lose this project over safety. It lost it over missing parts. [music] And the article's advice isn't to leave. It's to stop waiting for the committee and build those parts in the open

[music] in C++. How it works, how it breaks. This was Tracefile. If C++ got its own cargo tomorrow, would you start [music] your next project in it or is it too late? If you want the next fight like this, taken apart [music] from the primary sources, that's what Tracefile does. Subscribe so you don't miss it. >> [music]
