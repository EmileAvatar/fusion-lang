Youtube: https://www.youtube.com/watch?v=pFgkh59Pk28
Title: Learn C before it's too late

user notes:
fusion to be also as close to the hardwwarre.
string as a struct with the encoding, size built in rather than depend on null teerminator.
also if a string its to largee and needs to be broken. it can be split as an arrya each for its own seection.
if wee had to make string smaller. we still keep the struct and only add the size. encoding can be control in another varioable or project seeettings

Summary
## Why C is useful for understanding modern software

- C sits close to the hardware: many operating systems and foundational tools are written in it, and language runtimes and libraries often use C underneath. Learning C therefore helps explain what higher-level code ultimately relies on.    
- C also serves as a common interface between languages, so systems written in different languages can call one another through C-compatible interfaces.  
- C’s longevity matters less as a claim that every programmer should use it and more as evidence that its concepts remain relevant: newer languages may offer different features, but they still interact with C-based systems and abstractions.    

## Memory, pointers, and strings

- Think of memory as numbered byte-sized locations. A variable occupies some of those locations, while a pointer stores the address of another location; this explains how two variables can refer to the same underlying data.    
- In C, a string is a sequence of bytes ending with a zero byte, rather than an object that stores its length. To find its length, a program scans until it encounters that terminator; if it is missing, the scan can continue into memory beyond the string.    
- This low-level control also creates risk: Heartbleed resulted from a missing length check in OpenSSL, allowing vulnerable servers to expose up to 64 kilobytes of memory, potentially including sensitive data.  
- Memory safety bugs are a major security concern: the video cites findings that roughly 70% of serious security bugs at Microsoft and Google involved memory safety. Understanding C can help a programmer review generated or human-written code for issues such as freeing the same pointer twice and ask who is responsible for allocated memory.    

## Operating systems and program behavior

- A program relies on the operating system for resources such as memory, files, and processor time; it requests services through system calls. For example, C’s `printf` ultimately leads to a `write` request that sends bytes to the terminal.    
- On Linux, many interfaces are represented as files, including the terminal, keyboard, and storage devices; `/dev/null` is a special file that discards anything written to it.  
- The `fork` system call creates a copy of a running process, with both processes continuing from the point of the call. A shell can use this pattern to launch a command, while uncontrolled repeated forking can overwhelm a machine, so experiments should be isolated in a virtual machine.  
- C makes some address arithmetic visible: array indexing corresponds to moving through memory from an array’s address, which is why the video notes that `3[array]` is legal as an alternative to `array[3]`.  

## Learning C through practice

- The point is not necessarily to replace a higher-level language with C, but to use C to build a mental model of what code does to memory and the operating system. This understanding helps developers evaluate code and performance suggestions instead of accepting generated code blindly.    
- A practical starting exercise is to study variables, pointers, memory allocation with `malloc`, and deallocation with `free`, then build a small terminal program such as a version of `cat` or a simple game. Debugging a segmentation fault yourself makes memory mistakes concrete.    
- The video’s examples also show why low-level understanding can explain surprising behavior and performance: array access exposes pointer arithmetic, while Quake 3 used a bit-level inverse-square-root technique to speed up a game on older hardware.





Transcript
 Learn C before it's too late. And I don't mean C is dying, because C will outlive all of us. I mean you, because every month you let agents write your code, the part of your brain that knows what a computer actually does gets a little smaller. You can vibe code a SaaS in an afternoon, but you can't vibe code knowing what a pointer is, and that gap gets wider every year. So the few people who actually understand what the AI

wrote are only going to get more valuable. Picture your average Tuesday. Three agents running in three terminals, a playlist called deep focus coding 10 hours, and you, a senior prompt engineer, typing still broken, fix it for the 14th time. The app works, mostly. The tests pass because the agent wrote the tests. And if someone asked you how any of it actually touches memory, you'd fake a bad connection and leave the call. AI didn't start this,

though. JavaScript started the job years ago by hiding the computer from you, and AI just came in to finish it. Modern programming is a stack of layers. Your React app sits on a framework, on a runtime, on a JavaScript engine written in C++, on an operating system written in C, and at the very bottom, there's a CPU that has never heard of use effect. C is the bottom layer, and under it, there's only assembly and the 12 people

who enjoy writing assembly. Your operating system is written in C. So are SQLite, Git, Curl, Redis, and the Python interpreter, which means every time you run a Python script, you're secretly a C programmer with extra steps. When your Python code needs to be fast, it calls NumPy, and NumPy quietly hands the work to C like a manager taking credit for an intern's spreadsheet. C is also how languages talk to each other. If Python

wants to call a Rust library, they meet through a C interface, the same way two tourists who don't share a language end up both speaking bad English. C is from 1972, and since then, roughly every 5 years, someone announces the language that will finally replace it. C has attended every one of those funerals and brought snacks. C++ was supposed to be C with classes, and it grew into a language so big that nobody alive knows all of it, including the

committee that writes it. Go was co-designed by Ken Thompson, one of the guys who built Unix C's ancestor, and even he couldn't stop himself from giving it curly braces. Zig is a cool modern take on C, and one of its best features is that it can compile C, which is a very polite way of admitting C isn't going anywhere. Then there's Rust. Before the Rust evangelists show up in my comments with a 4,000 word essay,

yes, Rust is a great language and it's officially in the Linux kernel now, but it's mostly writing new drivers, and those drivers still talk to the kernel through C. Rust is built to protect you from mistakes you've never made, so learning it first is like getting a seatbelt lecture before you've ever seen a car. The borrow checker yells at you and you have no idea what crime you committed. C lets you commit the crime first, then you get a segmentation fault, which is

the computer's way of saying it's not angry, just disappointed. Here's the mental model every other language spends millions of dollars hiding from you. Your memory is one very long row of numbered boxes. Every box holds one byte and every box has an address, like houses on the world's most boring street. A variable is just a few of those boxes with a name taped on. In C, the number 42 takes four boxes and nothing else. In Python, the same 42

takes 28 bytes because it's a whole object with a type, a reference counter, and probably a small HR department. A pointer is just a box that holds the address of another box. People have been crying about pointers on Reddit since 2009, and a pointer is basically a sticky note that says, the thing you want is over there. And once you understand pointers, the Python bug where you change list B and list A changes too stops being haunted because you finally see that A and B

were two sticky notes pointing at the same house. Let me show you what C does to your brain with the most boring thing in programming, a string. In JavaScript, hello is an object. It knows its own length, it has methods, and it probably has a LinkedIn. In C, hello is six bytes sitting next to each other in memory, h e l l o and a zero. The zero is how C knows the string ended because the length isn't stored

anywhere. When you ask C how long the string is, it walks through the bytes one by one until it trips over the zero, like a guy feeling for the light switch in a dark room. If the zero is missing, C just keeps walking into memory that isn't yours and happily reads whatever it finds. In 2014, a missing length check in OpenSSL, which is written in C, let anyone ask a server to send back up

to 64 kilobytes of its own memory, including passwords and private keys. It was called Heartbleed, and around half a million of the internet's secure web servers were vulnerable. Once you've chased one of those bugs yourself, you read every other language differently because now you know exactly what the friendly ones are protecting you from. Now the AI bros in chat are already typing that Claude can write C, so why bother? And they're right. Claude can

write C. Claude can also write a 600 line function that frees the same pointer twice. And if you don't know what that means, you'll merge it, ship it, and find out about it from a CVE. Microsoft and Google both found that around 70% of their serious security bugs were memory safety bugs. The model learned to code from people who wrote those bugs, and it reproduces them with way more confidence. Knowing C is what turns you from the guy who presses

accept all into the guy who reads the diff and asks, who owns this memory? The prompt make it faster gets you slop. The prompt you're allocating inside the hot loop, move it out, gets you a fix. And only one of those two people ever learn C. C also introduces you to the most powerful person in your computer, the operating system, which is basically your landlord. Your program doesn't own anything. It rents memory, files, and

CPU time, and it has to ask politely every single time. Asking politely is called a system call. When you print hello world in C, printf eventually turns into a call to write, which tells the kernel to put those bytes into file number one because your terminal is just a file. On Linux, almost everything is a file. Your keyboard is a file, your hard drive is a file, and there's a file called dev null that deletes everything you write into

it, which is also how most managers read your status updates. Then there's fork. You call it once, the operating system clones your entire running program, and suddenly there are two of you, both continuing from the exact same line, like a sci-fi movie with a much smaller budget. Every time you type LS into your terminal, your shell forks itself and turns the clone into LS. Your terminal has been doing multiplicity under your nose this whole time. And if you write a

function that forks itself forever, you get a fork bomb, which fills your machine with clones until it freezes. So please only try that inside a virtual machine you don't love. And honestly, the best reason to learn C is that it's full of cursed knowledge that makes you feel like a wizard. In C, writing array three is just shorthand for take the address of the array, move forward three boxes, and read what's there. Under the hood, it's addition, and addition

doesn't care about order. So writing three array compiles, runs, and is completely legal C. And if you put it in a pull request, your coworkers will contact HR. Quake 3 shipped a function that calculates inverse square roots by pretending a decimal number is an integer and subtracting it from the magic constant 0x5f3759df. The original comment next to that line is just, what the And it made a 3D

game run fast on hardware from 1999. I'm not telling you to quit your job and rewrite your company in C. Please don't. Your company has enough problems. I'm asking for one weekend. Grab the K&R book or any free C course and turn off Copilot. The whole K&R book is about 270 pages, which is shorter than the terms and conditions of your AI subscription. Spend Saturday morning on variables and pointers, and Saturday night crying about pointers. Spend Sunday on malloc

and free and write your own version of cat or snake in the terminal. You'll get a segfault in the first hour and you'll fix it yourself with no clanker in the loop. And for the first time in months, your brain will produce something other than a prompt. Claude will happily write C for you all day. Understanding what that C actually does to your computer is the one part nobody can do for you. So learn it now while your brain still remembers how.