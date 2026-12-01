Youtube:https://www.youtube.com/watch?v=up495zjcH7k
Title: Everything You Need to Know About Goose Programming (Explained Like You're Five)


Sometimes a new language is valuable just because it makes people think differently. 
a new language can be valuable just because it makes people think differently.

# Summary
## Goose’s scope-based memory model

- Goose is a new programming language designed by Wouter van Oortmerssen and made public in late October 2026; it is distinct from other software projects that share the name “Go.” 
- Programs need memory for changing data, but memory must eventually be reclaimed: forgetting to free it wastes resources, while freeing it too early can cause crashes, corrupted data, or security flaws. 
- Languages handle this trade-off differently: C leaves cleanup to the programmer, which is fast but error-prone; garbage-collected languages reclaim memory automatically, but the collector costs time and memory and can pause execution; Rust checks ownership and borrowing at compile time to avoid many memory errors, but its rules can be difficult to learn. 
- Goose’s alternative is to organize data into compiler-managed **data stacks** rather than a general-purpose heap. New data is placed at the end of a stack, and when its scope ends, the stack’s marker moves back in one step, reclaiming the whole region without inspecting each object. 
- This is **bump allocation**: allocating memory simply advances a pointer. The compiler chooses the stacks and tracks which variables own data, aiming to provide memory safety without a garbage collector or programmer-written lifetime annotations. 

## Growth, references, and compact data

- A growing list often needs **reallocation**: moving its contents to a larger area. References to the old location then become invalid, so Rust prevents some reference-and-growth combinations; Goose instead ensures that at most one object on each data stack can grow, and that it sits at the top, where it can expand without moving. 
- Goose packs related data together and can represent references as relative offsets rather than full memory addresses. This can reduce pointer size, and it lets a data structure be written to a file or sent over a network in a form close to how the program uses it. 
- Because incoming bytes may be malicious or malformed, Goose verifies that relative references point to valid locations before the data is used; this approach aims to avoid the parsing, rebuilding, and allocation normally needed to load structured data. 
- Goose also aims to save space by storing each enum variant according to its own contents, constructing function results directly in their destination, and isolating worker-thread memory. Threads communicate through typed queues that copy messages, trading flexibility for fewer shared-memory race conditions and no locks or atomic operations in the language’s model. 

## Building programs and interpreting performance claims

- Goose compiles programs into a C file, so they can use a C compiler and call C libraries; it also includes a small C compiler. The command-line tools can run a file, build a program, or check code without running it. 
- The project’s 16-benchmark suite reports that Goose ran about 3.3 times faster than idiomatic C++, 1.16 times faster than hand-optimized C++, and 1.12 times faster than safe Rust, while using less memory in those comparisons. 
- In one example, a Goose order record used 29 bytes with no allocations, compared with 160 bytes and one allocation in the tested C++ version and 153 bytes and four allocations in the tested Rust version. 
- These results are promising but not conclusive: the language’s creators produced the benchmarks, independent real-world testing is still needed, and a discussion pointed out that modern C++ small-string optimization can change the memory comparison for short strings. 

## Trade-offs, maturity, and suitable uses

- Goose’s scope-based memory model is less comfortable when objects must remain alive for unpredictable periods, be accessed randomly, or form complex, changing networks of shared objects; frequently adding and removing strings in a hash table is one example of a potentially awkward fit. 
- Tightly packed collections of differently sized items are also harder to index directly, and Goose reportedly sacrifices some language flexibility, including certain closures and dynamic dispatch. 
- As a new language, Goose also has a small community, limited libraries, developing tools, uncertain long-term support, and no large companies reported using it in production. 
- It may interest language-design learners, developers optimizing allocation-heavy systems such as network proxies or telemetry pipelines, and programmers working with binary files or network messages; beginners and production teams may prefer to wait for broader tools, support, and independent testing. 
- Goose is notable as an experiment in which a human designed the language while an artificial-intelligence model reportedly implemented much of the compiler, benchmarks, and documentation; regardless of its eventual adoption, its memory and data-layout ideas may inform other languages and programs.



# Transcript
 Imagine you're five years old, and you have a toy box. Every time you get a new toy, you throw it in the box. Cars, blocks, dolls, a random sock. And when you want to play with something, you dig through the box looking for it. Over time, the [music] box gets messy. Some toys you stopped playing with ages ago are still in there taking up space. [music] And every so often, somebody has to come and clean

the whole thing out. Now imagine a different way. Instead of one big messy box, you have a long neat shelf. Every time you get a new toy, you put it right at the end of the row, next to the last one. No digging, no mess. And when playtime is over, you don't sort through anything. [music] You just say everything after this point goes away. Swipe. Clean shelf. Done in one move. That second way is basically the big

idea behind a brand new programming language that's been getting a lot of attention lately. It's called Go. And it's making a pretty bold claim. In its own benchmarks, it says it can run faster than C++, faster than safe Rust, use less memory than both, and still be memory safe without a garbage collector, without the complicated stuff Rust makes you write. Some very serious people have been paying attention, [music] including John Carmack, the legendary programmer behind games like Doom and Quake.

So in this video, I'm going to explain [music] everything you need to know about Go. First, in the simplest way possible, like you're five. And then for the people who already code, a little deeper, so you understand what's actually going on, why people are excited, what's genuinely clever about it, and what the honest [music] catches are. Because there are catches. And one part of this story is about AI, and it's honestly one of the most interesting parts.

Let's go. Before anything else, a quick warning because this will save you some confusion. There are a few different things [music] called Go in the tech world right now. There's a popular open source AI coding agent called Go. There's a database tool [music] for Go called Go. And there are some older hobby programming languages with the same name. This is about the new Go programming language made by a developer named Wouter van Ortmersen, which went public

in late October 2026. One tutorial even jokes about this. It says [music] that if you install Go, run the help command, and it starts talking about AI model providers, you've installed the wrong Go. Okay, now that we've got the right bird, let's start with the five-year-old version. Every program you've ever used needs to remember things while it [music] runs. Your name in a game, the messages in a chat, the items in a shopping cart, the

pixels of a photo. All of that has to live somewhere in your computer's memory. And here's the tricky part. Programs keep needing new space while they [music] run. More messages come in, more items get added, a picture gets bigger. So a programming language needs a way to hand out space and then later a way to take it back when it's no longer needed. If you hand out space and never take it back, your computer [music] slowly fills

up and gets slower and slower. If you take space back too early while something is still using it, things break in really nasty ways. Crashes, wrong data, and sometimes security holes that let attackers in. So the question every language has to answer is simple. Who cleans up the toys and when? For decades there have been three main answers. The first answer is you do [music] it yourself. That's languages like C. You ask for space and when you're done, you

give it back yourself. It's very fast, but humans forget or they give things back twice or they keep using something after they gave it back. Those mistakes have caused a huge number of bugs and security problems [music] over the years. The second answer is a helper does it for you. That's called a garbage collector and it's used by languages like Java, Python, JavaScript, and Go. Every so often a helper wanders through memory, figures out what's no longer

being used, and cleans it up. It's much safer and easier, but the helper takes time and uses extra memory, and sometimes it pauses your program at bad moments. The The answer is Rust. Rust has a very smart set of rules called ownership and borrowing. The compiler, the program that turns your code into something the computer can run, [music] checks your code very carefully before it runs. If you might be using something unsafely, it refuses to build your program. That

means no garbage collector and very few memory bugs. But the catch is those rules can be hard to [music] learn. Sometimes you have to add extra markings to your code called lifetime annotations to explain to the compiler how long things live. A lot of beginners say they spend their first few weeks fighting the compiler. [bell] So for years, the choice has kind of been fast but dangerous, safe but with a helper slowing things down, or safe and fast but harder to write.

Goose is trying to be a fourth answer. Remember the shelf from the beginning? Here's the five-year-old version of what Goose does. Most languages use a big area of memory called the heap. Think of the heap as that giant toy box. Things get put all over the place, [music] wherever there's room. Little things point to other things in other parts of the box, and keeping track of all of it and cleaning it up is the hard part.

Goose's big idea is simple and [music] kind of shocking. There is no heap at all. Instead, Goose uses neat shelves. It calls them data stacks. [music] When your program needs to store something new, Goose puts it right at the end of a shelf. When your program needs more room for something, it just keeps extending along the shelf. And when the part of your program that was using that stuff is finished, everything after that point is cleared away instantly.

One move, no digging, no helper wandering around. And here's the magic part. The Goose compiler is the one that figures out how many shelves your program needs and which things go on which shelf. You don't have to tell it. You don't have to write any special lifetime [music] markings like in Rust. You just write your code and Goose organizes the shelves for you. So to a five-year-old, Goose says, put your toys in a neat line. And when

playtime is over, I'll clear the whole line in one go, and you never have to clean up yourself. That's the core idea. Everything else in Goose comes from that one decision. Okay, now let's go one level deeper. This part is for people who already know a bit of programming. If you're totally new, stick with me anyway because I'll keep it as simple as I can. In Goose, every program is made from three [music] kinds of memory. The

normal call stack that every program has, some static data that exists for the whole program, and then a number of data stacks that the compiler decides on. [music] Each data stack is a big reserved area of memory with a marker that says this is where the next free spot is. When something new is added, the marker just moves forward. That's called bump allocation because you just bump the pointer along. It's one of the fastest ways to hand out memory that exists.

And freeing it [music] is just as fast. When a scope ends, which basically means when the block of code using that data is finished, the marker jumps back to where it was before. The whole area after it is now free with a single store. No loops, no checking [music] each item one by one. If you've ever heard of arena allocation or region-based memory, [music] this will sound familiar. Programmers in games and high-performance software have used

tricks like this [music] for a long time by hand. What Goose does is build that idea into the language itself and make the compiler responsible [music] for keeping it safe. Now here's the clever bit that makes this actually work. And it's subtle, so let me take it slowly. Normally, if [music] you have a list that grows, like a dynamic array, eventually it fills up its space. Then the language has to find a bigger space

somewhere else, [music] copy everything over, and throw away the old space. That's called reallocation. And reallocation causes [music] a famous kind of bug. If any part of your program was holding a reference to an item in the old space, that reference is now pointing at memory that's been thrown away. It's like someone moved house, but you still have [music] their old address written down. You go there and a stranger answers the door.

Rust stops that bug by refusing to let you hold a reference to something while you're growing the list. That's safe, but it can be frustrating, and people end up using workarounds like storing index numbers [music] instead. Goose takes a different approach. The compiler proves that on any one data stack, there's at most one thing that can grow, and it's always sitting right at the [music] very top. So when that thing grows, it just extends into the

empty space above it. It never has to move. It never has to be [music] copied, which means references into it stay valid even while you keep adding things. Think back to the shelf. If only the last toy box on the shelf is allowed to get bigger, it can always just stretch into [music] the empty space at the end. Nothing else ever has to be shuffled around. And because Goose can create as many separate stacks as it needs, if your

program has several things that grow, the compiler just gives them each their own shelf. That's why Goose can say it doesn't need lifetime annotations, [music] a borrow checker, or unsafe blocks. Each reference is tied by the compiler to the variable that owns the thing it points to. The compiler works out those relationships on its own. There's another part of Goose [music] that gets really interesting, and it's the part John Carmack seemed most excited about. In most languages, when you build a

structure in memory, like a customer order with a name and a list of items, the pieces are scattered. The order lives in one place, the name [music] lives somewhere else, the list of items lives somewhere else again, and they're connected with pointers, which are basically full memory [music] addresses. On modern computers, each pointer is usually 8 bytes. Goose packs things in line instead. The pieces sit right next [music] to each other in memory, and when one piece

needs to point to another nearby piece, it doesn't store a full 8-byte address. It stores a relative [music] reference, basically a small number that says the thing I want is this many steps away [music] from me. And that number can be just 1, 2, or 4 bytes. To a 5-year-old, a normal pointer is like writing down someone's full home address with the street, the city, [music] and the country. A relative

reference is like saying it's three doors down. Now, [music] here's why that matters so much. Because everything is packed together and everything points to things by distance instead of by absolute [music] address, a Goose data structure memory can work as a file format. You can take a chunk of memory and write it straight to a file in one go or send it over the network. And when you read it back, you don't have to rebuild

everything. The data is already in the shape your program uses. Normally, when programs load files or receive data from the Internet, they have to parse [music] it, read it, check it, convert it, rebuild objects, allocate memory for every little piece. Carmack's comment was that parsing file and network data is often around 100 times slower than it needs to be. Of course, you can't trust random data from the Internet. Someone could send you a file designed to trick your

program. So Goose includes a verification step. When you read untrusted bytes, it checks that all those relative references actually make sense and don't point somewhere they shouldn't before your program uses them. And by the way, this idea of using data directly without parsing [music] it isn't new for this creator. Wouter van Oortmerssen also created FlatBuffers, a serialization library from Google built around that same kind of thinking. So this is someone [music]

who has been obsessing over this problem for a long time. He also previously created another programming language called Lobster. A few more things worth [music] knowing. Goose also packs enums much more tightly. An enum or what some languages call an algebraic [music] data type is a value that can be one of several different shapes. In a lot of languages, every [music] possible shape takes up as much space as the biggest one. So the

small shapes waste [music] a lot of room. In Goose, each one only takes the space its own contents actually need. Functions in Goose build their results directly where they're going to end up instead of building them somewhere temporary and then moving them. Less copying. And threads, which let a program do several [music] things at once, work in a very strict way. In Goose, worker threads share nothing. Each one has its [music] own private memory and they talk

to each other by sending messages through typed queues, which copies the the across. That means there are no locks and no atomic [music] operations in the language. You give up some flexibility, but you get rid of a whole family of really painful bugs where two threads accidentally mess with the same data at the same time. So how do you actually run a Go program? Go compiles your code into a single C file, which means it can run basically

anywhere that has a C compiler, and that's [music] almost everywhere. It can also call normal C functions directly, so you can use existing C [music] libraries. It also comes with a small built-in C compiler called tiny cc. So you can run a Go program straight away without setting up a separate build step. The classic [music] first program, Hello World, looks a lot like Rust. You write fn main, open some curly brackets, and

inside you call print with the text Hello Go. That's it. Every program starts at main, [music] just like in C and Rust. To run it, you type go followed by the name of your file. To build a proper program, you type go build. And if you just want to check your code for mistakes without running it, there's go check. Okay, now let's talk about the numbers [music] because this is the part everyone's sharing, and it's also the

part where you need to be careful. According to the project's own benchmark suite, which has 16 [music] different benchmarks, Go ran about 3.3 times faster than idiomatic C++, [music] which means normal everyday C++ code. It ran about 1.16 times faster [music] than hand optimized C++, and about 1.12 times faster than safe Rust. And it used less memory than all of them, around 1.9 times less than normal

C++, 1.3 times less than hand optimized C++, [music] and 1.2 times less than safe Rust. There's one example that really shows the difference in memory, a simple order record with some customer info and item info. In Go, it took 29 bytes with zero memory allocations. The C++ version using standard strings and vectors took 160 bytes and one allocation. The Rust version took 153 bytes and four [music] allocations.

29 bytes versus over 150, same information. Those are exciting numbers, but please hear the next part because it matters. These are the project's own benchmarks. The people who built the language also wrote the tests. That doesn't mean they're wrong, and to be fair, the benchmark suite reportedly includes cases [music] where Goose loses, not just wins, but it does mean we need independent people to test it on real-world programs before we treat those numbers as settled.

And in the online [music] discussion, some experienced programmers pushed back. For example, one person pointed out that one of the tutorials claims about C++ strings wasn't quite right because modern C++ has a trick called [music] small string optimization that avoids extra memory allocation for short strings. So the honest summary is very promising, very clever, but early. Now the part of this story that a lot of people found surprising, Goose was designed by a human. Wouter

came up with the language ideas, the rules, and the design, but according to the project, most of the actual implementation, the compiler, the benchmarks, and the documentation was built by an AI model called Claude Fable from the company Anthropic. Reports describe the compiler as around 30,000 lines of C++. It also comes with a VS Code extension and standard libraries for things like graphics, audio, user interfaces, and physics. And according to coverage of the [music]

project, the author described it as an experiment in using AI to implement a completely new language, not [music] just copy an existing one. That's a big deal. Whatever you think about AI, a compiler for a brand new language with an unusual memory model is about as complex as software gets. And the reaction online was mixed, which [music] I think is fair. Some people were amazed. Others said the documentation clearly read like it was written by AI and that they found that

off-putting. One person in the discussion literally asked the author [music] to de-AI the docs. There was also a really interesting comment from someone who said they ported some Rust algorithms to Goose with the help of an AI model, got faster code, and then found that a lot of the speed up carried back over to Rust once they applied the same ideas there. I think that comment [music] says something important. Even if Goose itself never becomes popular, the ideas

in it might still make other code faster. Sometimes a new language is valuable just because it makes people think differently. So what are the real catches? [music] Because every design gives something up, and Goose gives up quite a bit. The biggest one is that everything in Goose is tied to scopes. Data lives as long as the part of the program that owns it, and then it's gone. That's what makes it so fast and safe, but some programs don't fit that shape very well.

If your program needs a big pool of objects that live for a long, unpredictable time, that you jump around in randomly and that [music] point to each other in complicated webs, Goose's model gets awkward. Think of things like a big in-memory database with lots of updates or a complicated graph of shared objects that keep changing. Coverage of Goose describes [music] long-lived random access heaps and deeply shared mutable object graphs as weak spots and says the model can feel restrictive for general application code.

One person in the discussion asked a very practical question. How would you build a hash table where strings are constantly being added and removed? That's a really common thing in everyday programs, and it's a hard fit for a model where memory is mainly freed when a scope ends. Another commenter pointed out that a similar idea called Regions was tried years ago in research versions of the ML family of languages and that it was eventually seen as a dead end for programs that use a lot of memory.

Goose may have solved some of those old problems, but that history is a good reason to stay curious and careful at the same time. There's also a limitation with lists of things that each have different sizes. If every item is a different size packed tightly next to each other, you can't just jump to item number 50 by doing a simple calculation. You either walk through them [music] in order or you keep a second list that remembers where each one starts. And reportedly Goose

also gives up some flexibility that other languages have, like certain kinds of closures and dynamic dispatch. And then there's the usual stuff that every brand [music] new language has to deal with. A small community, few libraries, tools still being built, unknown long-term support, no big companies using it in production yet. So, who is Goose actually for [music] right now? Honestly, I think Goose is great for three kinds of people today. First, people who love programming

languages and want to understand new ideas. Even if you never [music] use Goose for a real project, reading how it works will teach you a lot about memory, performance, [music] and language design. Second, people writing very performance-sensitive code where memory allocation is a big cost. Coverage of the project mentions things like network proxies, [music] telemetry pipelines, and trading systems. Basically, programs that process a lot of data very fast, where every allocation and every copy matters.

And third, people who work a lot with binary data, files and network messages, and are tired of slow parsing. That relative reference and file format idea is genuinely powerful. Who should probably wait? If you're a beginner learning your first language, I wouldn't start with [music] Goose. Not because it's bad, but because you'll want lots of tutorials, lots of libraries, lots of people to ask for help, and lots of job postings. [music]

That's still Python, JavaScript, C, Rust, Go, and so on. And if you're building a big production product for a company, you'll probably want to wait until Goose has been tested a lot more by people outside the project. So, let's bring it all the way back to the toy box. [music] For years, programming languages have basically given you three choices for cleaning up memory. Clean it yourself and risk mistakes, [music] hire a helper who

slows things down, or follow strict rules that can be tough to learn. Goose is trying a fourth way. Put things in neat lines. Let the compiler [music] figure out the lines for you. And when you're done, clear everything away in one move. Will it take over the world? Probably not anytime soon. Most new languages don't. But that's not really the right question. The better question is, does it show us something new?

And I think the answer is yes. It shows that a language can be memory safe without a garbage collector and without lifetime annotations, [music] at least for a lot of programs. It shows that data can be shaped so well that files and network messages don' need slow parsing. And it might be one of the clearest [music] examples so far of a human designing something new and an AI building most of it. If you want to try it, the project is

open source under the [music] Apache 2.0 license. Look for it the Goose programming language by Ardpel on GitHub. They have a tutorial, a specification, sample programs, benchmarks, and [music] a standard library. Just make sure you download the compiler and not the AI agent with the same name. Now I want to hear from you. Would you try Goose? Do you think a language with no heap at all could work

for real-world apps? And how do you feel about a compiler being mostly written by AI? Is that exciting, scary, or both? Tell me in the comments. And if you want me to go deeper into memory management itself, like the stack versus the [music] heap, garbage collectors, and how Rust's borrow checker really works, let me know and I'll make that the next video. See you in the next one. >> [music]
