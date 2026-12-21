Youtube: https://www.youtube.com/watch?v=LCU3lEyehj4
Title: Anthropic Made a New Programming Language: Rattle vs Rust

--- user notes ---

1. the contract soundss intersting, but to me the function signaturee is the contrract.
2. "Requires says the index must be smaller than the length." how does fusion handle index loops? how is the size calculated when we to like somearray.len() wheen used in a loop

--- summary
The video compares **Rattle**, an experimental language from Anthropic, with **Rust**. It presents Rattle as a research project exploring how machine-checked proofs could help make software safer, especially when AI writes code. 

### Why Anthropic built Rattle

The video argues that tests only cover inputs people think to try. Formal verification instead aims to prove that code meets its requirements for every possible input, with a machine checking the proof. 

Rattle uses contracts such as “the index must be within the list.” Callers must prove those conditions when the program is compiled. If the proof fails, the program does not build, and the finished program avoids that runtime check. 

### How the proof chain works

Rattle turns code into an intermediate form, where contracts become proof goals. Some goals can be solved automatically, while harder ones need written proofs. Its compiler backend then generates machine code and must prove that the code’s meaning stayed intact. 

The video says Rattle’s syntax, type system, intermediate representation, and standard library follow Rust’s closely. Both languages are memory-safe by default and lack a garbage collector, but Rattle also aims to verify unsafe code and its compiler backend. 

### Rattle compared with Rust

| Area | What the video reports |
|---|---|
| **Safety** | Rust catches an out-of-bounds access while the program runs. Rattle’s contracts are meant to prevent the invalid program from building, though the video did not independently test that result.  |
| **Speed** | Anthropic’s preliminary benchmark reports that its verified Zlib version unpacked files about 1.9 times as fast as the tested Rust Zlib library. The video notes that the benchmark was tuned for one processor and that the results had not been checked independently.  |
| **Compile time** | Rattle aims for debug builds ten times faster than Rust, but the video says no measurement had been published.  |
| **Memory use** | The video reports no published memory measurements or claims.  |
| **Maturity and portability** | Rust has a large ecosystem and runs on many platforms. Rattle is a research preview for x86 Linux, and building its compiler requires a powerful machine and several hours.  |
| **Proof-writing cost** | The examples contain more proof and specification lines than code lines. The video reports ratios ranging from about 2.5 proof lines per code line for Zlib to nearly 9 to 1 for a small verified compiler.  |

**Bottom line:** Rust is presented as a mature language for shipping software today. Rattle is an early research project testing whether proofs checked down to machine code can make software more dependable as AI produces more code.


--- transcript 

 This week, Anthropic released its own programming language. It's called Rattel, and if you know Rust, it will look very familiar. The difference is a promise Rust doesn't make. A Rattel program comes with a proof that it does what it says, checked all the way down to the machine code. And in Anthropic's own benchmark, their proven Zlib unpacks files about 1.9 times as fast as Zlib RS, a library written in Rust.

So in this video, I want to explain what Rattel is and why Anthropic built it, and then put it next to Rust and compare them on safety, speed, compile time, memory, and what all that proof costs. Rattel went up on GitHub on December 17th as a single commit called initial release. In two days, it passed 16,000 stars. The first line of the README sets expectations. It's a research preview, it's not maintained, and it doesn't

accept contributions. The repo holds three big pieces. Rattel itself with its compiler and standard library, ANT, a proof checker where the proofs are written, and a model of an X86 processor running Linux, written so that it can be reasoned about. Anthropic describes Rattel as a Rust-like language with three goals. Correctness down to the executable's bytes, debug builds 10 times faster than Rust, and fast binaries. To see why it exists, think about how

code gets written now. You ask an AI model for a feature, and a few seconds later, you get 200 lines. Then you need to know if those lines are right. You can read them, but nobody reads everything, especially when the next change brings another 200. You can write and tests are useful, but a test only checks the inputs you thought of. The bug is usually in the case nobody tried. And the case nobody tried can be

expensive. In July 2024, a CrowdStrike update crashed millions of Windows computers. Their own report says the code expected 21 inputs. It was given 20, and it read past the end. Anthropic's answer is in the readme. They believe formal verification is a critical technology for building correct and secure software when language models write most code. Here's the difference in one picture. Think of every possible input as a dot. A test shines a flashlight on a few

dots. A proof is an argument that covers every dot at once. The idea is simple to say. Instead of trusting the code or testing some of it, you prove it, and a machine checks the proof. And as models get smarter, they can help write those proofs, too. First, two ideas you need. A list in code is like a row of lockers numbered from zero. Three lockers means the last one is number two. Asking for locker number three is the

classic off-by-one bug. There's no locker there, so the program either stops or, worse, reads memory that belongs to something else. Second, a check can happen at two moments. At compile time, once, when your code is turned into a program, or at runtime, every single time the program runs, on every user's machine. Now, real code. This is from the readme. A function that returns one item from a list by its position.

In Rust, every time you do that, the program checks that the position is inside the list. If it isn't, the program stops with an error while it's running. Rattle does it differently, with a contract. Think of a vending machine. It requires the right coins and it ensures you get the drink you picked. Paying is your job, not the machine's. Rattle's version of the function has no check inside. The contract sits on top. Requires says the index must be smaller

than the length. Ensures says what you get back is the item at that index. Now the burden moves to the caller. Every piece of code that calls this function has to prove the index is in range, and if it can't, the program doesn't build. So the check happens once at compile time for every possible input, and the finished program doesn't pay for it while it runs. One more idea. A compiler is a translator. It turns the code you write into the tiny steps a processor

understands, like move this, add that, jump there, and finally into raw bytes. Under the hood, the compiler turns your code into a simpler middle form called MIR, and the contracts become proof goals on it. The easy ones are solved automatically. The hard ones need a written proof. Then Rattle's own compiler backend turns that into X86 machine code, and the backend has to prove that it kept the meaning of the program. Rust hands this step to LLVM, which is

tested very well, but not proven. So the chain goes from your source code through the proof to the actual bytes the processor runs. So how close is it to Rust? Very close. The README says Rattle's syntax, type system, MIR, and standard library all follow Rust's, and its borrow checker follows Polonius, the next borrow checker the Rust project is building. Memory safe means a program only touches its own memory, like only walking into

your own house on a street. Heartbleed, in 2014, was one missing bounce check that let servers hand out up to 64 kilobytes of their memory to anyone who asked. Both languages are memory safe by default and both have no garbage collector. The differences are in what gets proven. Rust's [clears throat] safety stops at the unsafe keyword. Inside an unsafe block, you're on your own. Ratel checks unsafe code, too. It

can prove what a function does, not just that it doesn't break memory, and even its compiler backend is proven. And Rust is more than 10 years old, runs on almost everything, and has a huge package ecosystem. Ratel runs on X86 Linux only and has no package registry. Now let's put them side by side. First, a confession. Ratel needs an X86 Linux machine with 32 gigabytes of memory and building the compiler takes 4 to 6 hours.

My Mac has 8 gigabytes and an Apple chip, so I couldn't run Ratel myself yet. So, here are the rules. The Rust test you'll see, I ran on my Mac. The speed numbers come from Anthropic's own benchmark and I'll say so every time. And the line counts, I counted myself from the repo. Round one, safety. I wrote a tiny Rust program with the most common bug there is, a loop that

goes one step too far. The list has three scores. The loop asks for four. Rust prints the first three, then stops with an error. Index out of bounds. The length is three, but the index is three. That's Rust doing its job. The bug is caught, but only while the program is running and only when that input actually happens. Then wrote the same loop with the check turned off, which is what Rattle's version does. In release mode, Rust

built it without a warning. It printed three scores and then the program died with no message at all. In Rattle, this is exactly the case the contract is for. The caller would have to prove that index three is smaller than the length three, which it isn't. So, according to the README, that program never builds. I haven't seen that error with my own eyes yet, so I'm marking it as what Anthropic says, not what I measured.

First, what's being measured? Zlib is the code that unzips files. The test unpacks a pile of compressed files and divides the size by the time. More megabytes per second means faster. Round two, speed. Anthropic tested their proven zlib against six well-known libraries on 42 files they didn't tune on on an AMD server processor. Two of those libraries are written in Rust. Zlib RS unpacked about 990 megabytes per second. Minizoxide, about

615. The fastest Rattle version unpacked about 1,880. That's about 1.9 times zlib RS and about three times minizoxide. It also beat libdeflate, a C library and the fastest unproven one in their test, which did about 1,180. Anthropic calls these results preliminary, and they say themselves it was tuned on one kind of processor and is missing some features of a full zlib. Nobody outside Anthropic has checked

these numbers yet. Round three, compile speed. Anthropic says Rattle aims for debug builds 10 times faster than Rust and less than a tenth a second from an edit to a new binary. The keyword is aims. That's a goal in the README and there's no published measurement yet, so this round has no numbers. Round four, memory. This one is even shorter. The threat model says they make no claims about time or memory usage, and the benchmark notes say memory isn't measured.

So, for compile speed and memory, nobody knows yet. That's something we can test once Rattle runs on a real machine. Round five, the price of proof. A proof isn't free. Someone has to write it and it has to live somewhere. I counted the lines in Anthropic's three main examples. The Zlib has about 7,000 lines of Rattle code and 17,000 lines of proofs and specifications. About two and a half lines of proof for

every line of code. The Raytracer is about 4 to 1, and the small verified compiler is almost 9 to 1. That's why the README keeps talking about AI. It even ships two skills you can hand to a model so the model can write the proofs for you. And the toolchain itself is heavy for now. Building it from source takes hours. It needs a big machine, and Anthropic lists known holes in both Rattle and its proof checker.

So, here's the scoreboard with facts only. On safety, Rust catches the bug while running. Rattle says it refuses to build it. On speed, Anthropic's own numbers put their proven Zlib at about 1.9 times the fastest Rust library they tested. Compile speed and memory, no data yet. And the price is real. Two and a half to almost nine lines of proof for line of code, x86 Linux only, and a research preview that isn't maintained.

Rust today is a language you ship products in. Rattel is a research project that asks what programming looks like when AI writes the code and a machine checks the proof. If you want me to rent a big Linux machine and test Rattel against Rust myself, tell me in the comments what I should build. And if this helped, like, share, and subscribe for more videos like this.