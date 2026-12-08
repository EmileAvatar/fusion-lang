Youtube: https://www.youtube.com/watch?v=v3-5rKKhbzM
Title: Goose vs Rust vs C++ | I Tested an AI-Built Language

Summmary
## Goose’s design and memory model

- Goose is a new language designed by Wouter van Oortmerssen, an experienced language and engine developer; an artificial intelligence (AI) system generated much of its compiler, benchmarks, examples, and documentation from his design and rules.  
- Instead of using a heap, Goose stores data in compiler-planned stacks: adding data moves a pointer, and leaving the owning scope frees the whole stack at once. This avoids allocators, garbage collection, reference counting, and destructors.    
- Goose aims to prevent invalid references without Rust’s lifetime annotations: its compiler tracks what owns each reference and rejects code where a reference could outlive its owner. Its data does not move as collections grow, so existing references remain valid.    
- Data layout is central to its performance. Goose stores related values compactly and inline, reducing allocations and scattered memory access; this can help the processor read data efficiently.  
- Goose can store enum variants at their actual sizes rather than reserving space for the largest variant. It also uses small offsets for links, allowing data structures to be saved or loaded in bulk; it checks links during loading to reject invalid or malicious files.  

## Performance: where it wins and loses

- Goose’s project reports results from 16 benchmarks: it is about 3.3 times faster than ordinary C++, 1.16 times faster than hand-optimized C++, and 1.12 times faster than safe Rust, while using less memory in those tests. The largest reported advantage is on records, where Goose is more than four times faster than Rust.    
- These results depend on workload: Goose’s compact representation is especially suited to records and nested, variable-sized data such as parsers, trees, and game data. It shows no advantage on flat-array number crunching and runs at about 0.82 times Rust’s speed on a calculator-style interpreter benchmark.    
- Treat the benchmark results cautiously: they were chosen by the Goose project, are small, and have not yet been independently tested. They include cleanup time, which favors Goose’s one-step freeing but may matter less for long-running servers; Rust developers can also use arenas or unsafe code to apply similar techniques.    

## Trying Goose and practical limits

- Goose can be downloaded for Windows, Linux, and Mac, unzipped, and added to the system path. It compiles to C and includes a small C compiler for running source directly; for a native build, its build command uses the C compiler already installed on the machine.  
- Its compiler can reject a reference to data that is about to be freed, with an error identifying the variable that owns the referenced data; this is an example of its ownership checks working at compile time.  
- Goose is still new, with a compiler of about 30,000 lines and no large library ecosystem, including missing web frameworks, database drivers, and machine-learning tools. Its memory model also imposes constraints: recursive calls cannot keep growing data, some arrays can be iterated over but not indexed, escaping closures and function pointers are absent, and the whole program must be compiled together.    
- The source recommends trying Goose for learning, experiments, parsers, tools, and game data, but not yet relying on it for production systems, because its ecosystem and independent evidence are limited.




Transcript

 What if I told you a brand-new programming language just came out that beats Rust, runs more than three times faster than everyday C++ and uses less memory than both? And the wildest part, the man who designed it didn't write most of the code, you all did. This is Goose. It went public a few weeks ago [music] and it's already got people like John Carmack talking. In this video, I'll show you the actual benchmarks against Rust and C++, the

code side by side where Goose wins and where it loses. Then I'll install it and run it myself so you can try it today. And I'll give you my honest take on whether you should actually use it because there are a few catches. But first, you [music] need to know who built this because this is not some random weekend project. Goose was designed by Wouter van Oortmerssen, a Dutch programmer who has been building languages and engines for over 30 years.

In 1991, he created Amiga E, one of the most popular programming languages on the Amiga computer. [music] In 1993, he made a tiny, deliberately strange language called False. That one little language helped start a whole wave of esoteric programming languages, the weird ones programmers build just to see what's possible. [music] He built the Cube engine, the first fully multiplayer capable engine in just 64 kilobytes of compressed code.

He worked at Crytek on the original Cry engine and Far Cry. And at Google, he created FlatBuffers, a serialization library with more than 23,000 stars on GitHub. And he worked on WebAssembly. So when this guy says he's made something faster and C++ people listen. Here's the twist. He actually designed Goose years ago and started building it, but he was running a game studio and there was never time to finish it. Then Claude Fabel came out.

He described his design, set the rules and coding standards, and Claude wrote the compiler, the benchmarks, the samples, and the docs. In his own words, it's an in using AI to build a brand new language, not copy an existing one. So what makes Goose different? It has no heap. In almost every language, when your program needs memory while it's running, it asks for it from the heap. Think of a giant warehouse where every box gets put wherever there's space.

Someone has to find that space. Someone has to clean up afterwards. In C++, that's you. In Rust, the compiler [music] makes you prove you did it right. In Python or Java, a garbage collector does it, and every now and then it pauses your program to tidy up. Goose throws the warehouse away. Every piece of data lives on a few neat stacks that the compiler plans ahead of time. New data goes on top, and drawing just moves the pointer.

And when the code that owns that data finishes, the whole stack is freed in one step. A structure with a million elements, nested as deep as you like, is freed [music] with a single write to memory. No allocator, no garbage collector, no reference [music] counting, no destructors. And because data never moves, a reference into a growing array stays valid. [music] Push a million more items, and the reference you took at the start still works.

In C++, that's a classic [music] way to crash your program. It's also memory safe like Rust, but without Rust's lifetime annotations and with no unsafe keyword at all. The compiler works out on its own what every reference belongs to and refuses code where a reference could outlive its owner. So why is [music] it faster? Mostly because of how it lays out data. Take one customer order with a name and a couple of items.

In C++, that order takes 160 bytes and a separate memory allocation. In Rust, 153 bytes [music] and four allocations. In Goose, 29 bytes, zero allocations. Everything is packed into one continuous block with no [music] pointers inside it. And that matters because your CPU loves reading memory in a straight line. When data is scattered, the processor keeps waiting. When it's packed, it just streams through. Goose even shrinks [music] enums.

In most languages, every value of an enum takes as much space as its biggest variant. Goose can store [music] each one at its real size. On the benchmark that tests this, that's four times less memory than a Rust enum and twice the speed. And because its links are small offsets instead of full pointers, a whole data structure [music] can be saved to a file in a single write and loaded back with a single read. Goose checks every [music] link on the

way in, so a corrupted or malicious file is rejected instead of crashing your program. That part caught John Carmack's attention, the legendary programmer behind Doom and Quake. He called the idea really interesting and pointed out [music] that parsing files and network data is often a hundred times slower than it needs to be. Here's the same order record in all three languages, C++ [music] and Rust. Look familiar? A string and a vector of items.

Goose looks similar, but notice those words like var, int. [music] They tell the compiler to store everything in line at exactly the size it needs. Now the numbers. [music] The Goose project ran 16 benchmarks against C++ and Rust. Against everyday C++, the kind most people actually write, Goose is about 3.3 times faster. Against hand-optimized C++, written by someone who really knows what they're doing, it's about 1.16 times faster.

[music] And against the best safe Rust, about 1.12 times faster [music] using less memory than all of them. So be careful with headlines. Three times faster than C++ is against ordinary C++. [music] Against expert C++ and good Rust, the win is more like 12 to 16%. [music] Still impressive, just not magic. The biggest win is on a records benchmark, [music] exactly that kind of order data.

There, Rust beats C++ and Goose still beats Rust [music] by more than four times. And here's what I really respect. The project also shows where Goose loses. On a simple number crunching benchmark over flat arrays of floats, [music] there's no advantage at all and the design never claimed there would be. And on a calculator style interpreter benchmark, Goose is slower than Rust at about 0.82 times its speed. That honesty matters because it tells you exactly where Goose

shines, data with lots of small [music] nested variable size pieces. Parsers, trees, records, game data. Enough reading. Let's try it. Setup is surprisingly easy. There are ready-made downloads for Windows, Linux, and Mac. You unzip it, put it on your path, and that's it. And here's a neat trick. Goose compiles to C and it ships with a tiny C compiler built in. So you can run a program straight from

the source file with no build step at all. When you want full speed, Goose build turns it into a native program using the C compiler already on your machine. Now let me try to break it. Here I'm keeping a reference to something that's about to be thrown away. In C++, this compiles and crashes later. In Goose, it refuses to compile [music] and the error tells me exactly which variable that reference belongs to. The code for everything I ran is linked

in the description so you can try it yourself. Okay, [music] time for the honest part. First, these are Goose's own benchmarks. The author chose them and they test exactly the things [music] Goose was designed to be good at. When it hit Hacker News, people pointed out that the tests are small and Goose may well be tuned for them. There are no independent benchmarks yet. Second, [music] the timing includes the whole run, start to finish, including cleanup.

And cleanup is exactly where free everything in one step shines. In a server that runs for weeks, that advantage gets smaller. Third, it's compared against safe Rust. Rust developers who use arenas or unsafe code can use many of the same tricks. Fourth, it's brand new. The whole compiler [music] is about 30,000 lines. There's no big package ecosystem. On one programming forum, the very first reply to the news was simply nice, but does it have any libraries?

No web framework, no database drivers, no machine learning stack. If you need those today, [music] you're writing them yourself or calling C. And the memory model asks something of you. You have to think about where your data lives and how long it lives. Recursive functions [music] can't keep growing data across a recursive call. Some arrays can be looped over, but not indexed. There are no closures [music] that escape, no function pointers, and the

whole program has to be compiled together. So here's my verdict. As a piece of engineering, Goose is genuinely [music] clever, and the design is backed by someone with 30 years of credibility. For learning, experiments, parsers, tools, and game data, absolutely try it. For a production system your company depends on, not yet. Watch it, [music] star it, play with it, but keep shipping with Rust for now. But the most interesting thing about

Goose [music] might not be the speed, it's how it was made. One experienced human with a design he'd carried around for years, and an AI that turned that design into a working compiler, benchmarks, and docs. That's a glimpse of what building software might look like soon. [music] The ideas and the judgment still came from a person. The typing didn't. Would you try Goose or stick with [music] Rust? Tell me in the comments.

And if you want to see me put it to a real test, subscribe.
