The two reports are referring to an important distinction in software security:

- **Memory safety** – preventing software from accessing, modifying or using memory incorrectly.
- **Other security vulnerabilities** – weaknesses in authentication, permissions, encryption, application logic, network communication, configuration and other areas.

Even if a programming language eliminates 100% of memory-safety vulnerabilities, the application can still be vulnerable to attacks.

This is particularly relevant to Fusion: memory safety should be a foundation, not the entire security model.

## **1. What happened to the other 30%?**

The Microsoft figure comes from its security research published in 2019. It found that approximately 70% of vulnerabilities it fixed were related to memory safety.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://www.microsoft.com\&sz=32)

microsoft.com+1



The remaining 30% is not one specific category. It is a mixture of different weaknesses.

Here are the major categories you need to consider:

| Vulnerability category           | What it means                                                                    |
| -------------------------------- | -------------------------------------------------------------------------------- |
| 1. Authentication flaws          | Incorrectly verifying who a user is                                              |
| 2. Authorization flaws           | Allowing users to access things they shouldn't                                   |
| 3. Injection attacks             | Executing malicious input as SQL, commands or code                               |
| 4. Cryptographic weaknesses      | Weak encryption, poor key handling or outdated algorithms                        |
| 5. Input validation              | Accepting malformed or unexpected data                                           |
| 6. Logic flaws                   | Application behaves incorrectly in a way attackers can exploit                   |
| 7. Race conditions               | Two operations interfere with each other in an unsafe way                        |
| 8. Information disclosure        | Exposing passwords, tokens, personal data or internal information                |
| 9. Configuration errors          | Leaving services, ports or permissions unnecessarily exposed                     |
| 10. Network vulnerabilities      | Insecure communication, protocol weaknesses or inadequate certificate validation |
| 11. Denial of service (DoS)      | Making an application or service unavailable                                     |
| 12. Supply-chain vulnerabilities | Compromised libraries, dependencies or build systems                             |

An important distinction: these categories overlap. For example, an injection vulnerability can also result from poor input validation.

## **2. Google's reduction in memory-safety vulnerabilities**

I believe this is the Google research you remember.



Major improvement

&#x20;Google reported that Android's memory-safety share of vulnerabilities fell from 76% in 2019 to 24% in 2024.



Android memory-safety vulnerabilities

Percentage of reported vulnerabilities attributed to memory safety.

0%25%50%75%100%201920222024

Sources: Google's Android security research.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://security.googleblog.com\&sz=32)

blog.google+1



The important part is that Google didn't achieve this by simply fixing millions of individual bugs.

It changed the development strategy:

- New Android components increasingly use memory-safe languages such as Rust.
- Existing C and C++ code is maintained rather than immediately rewritten.
- Memory-safety detection tools are used on existing native code.
- New memory-unsafe code is reduced.

This is a very useful case study for Fusion.

One particularly interesting finding from Google: in 2022, memory-safety bugs represented only 36% of Android vulnerabilities, but accounted for:

- 86% of critical-severity vulnerabilities.
- 89% of remotely exploitable vulnerabilities.
- 78% of confirmed exploited vulnerabilities.

This demonstrates something important: **not all vulnerabilities carry the same level of risk.**&#x20;

[image](https://www.google.com/s2/favicons?domain=https://security.googleblog.com\&sz=32)

blog.google



The 24% figure in 2024 is the latest figure in the particular Google report I found. It wasn't below 20% yet.

## **3. What should Fusion protect against?**

I would approach Fusion security in layers. Memory safety is only the first layer.

Here is how I would design its security model.

## **Fusion security architecture**

**Layer 1 – Memory safety**

Ownership, bounds checking, lifetime management, no use-after-free, no dangling pointers.

**Layer 2 – Concurrency safety**

Data races, atomic operations, service isolation, deadlocks, thread-safe shared state.

**Layer 3 – Type and data safety**

Strong typing, null safety, input validation, safe conversions, serialization validation.

**Layer 4 – Access and permission safety**

Authentication, authorization, access control, privilege separation.

**Layer 5 – Application and execution safety**

SQL injection, command injection, resource exhaustion, unsafe file access, execution limits.

**Layer 6 – Operational security**

Cryptography, secure networking, dependency verification, logging, auditing and secure configuration.

## **4. Specific features I would introduce into Fusion**

These are features worth considering at language/compiler/runtime level.

| Feature                      | Protection                   |
| ---------------------------- | ---------------------------- |
| Default ownership            | Memory corruption            |
| Bounds-checked arrays        | Buffer overflows             |
| Immutable by default         | Unexpected modification      |
| Service isolation            | Shared-state interference    |
| Atomic transactions          | Race conditions              |
| Strong type system           | Invalid data and conversions |
| Null-safe types              | Null reference errors        |
| Safe SQL interface           | SQL injection                |
| Safe command execution       | Command injection            |
| Capability-based permissions | Unauthorized access          |
| Resource limits              | Denial of service            |
| Secure serialization         | Malformed or malicious data  |

### **Three particularly interesting ideas**

**A. Capability-based permissions**

Instead of allowing every function to access the filesystem, database or network, a function must receive permission explicitly.

Example:

```
service CustomerImporter {
    permissions {
        filesystem.read("/imports")
        database.write("Customers")
    }

    function Import() {
        // Only permitted operations available here
    }
}
```

The compiler checks whether the service has permission to perform the operation.

**B. Safe database operations**

Fusion should make parameterized queries the natural default.

```
database.query(
    "SELECT * FROM Customers WHERE CustomerID = ?",
    [customerID]
)
```

This prevents user input from becoming executable SQL.

**C. Resource limits**

Your service model could introduce resource restrictions.

```
service ReportGenerator {
    limits {
        memory = 256MB
        timeout = 30seconds
        workers = 4
    }
}
```

This helps prevent resource exhaustion, although the runtime must enforce these limits.

## **5. My recommendation for Fusion**

I would establish the following security priorities:

1. Memory safety – compiler-enforced ownership and lifetime rules.
2. Concurrency safety – service isolation and atomic shared-state operations.
3. Type safety – prevent invalid states and unsafe conversions.
4. Input safety – validate all external data.
5. Permission safety – explicit capabilities for sensitive operations.
6. Execution safety – resource limits and controlled execution.
7. Cryptographic safety – secure standard libraries rather than developers implementing their own encryption.
8. Dependency safety – verify external libraries and their versions.

**One important architectural decision:** Don't try to solve all security problems inside the programming language itself.

For example:

- The compiler should prevent memory corruption.
- The runtime should enforce resource limits.
- The standard library should provide safe SQL, networking and cryptography.
- The application developer should define business permissions and authentication rules.

That separation will make Fusion considerably more practical.

For further reading:

- [Microsoft – We Need a Safer Systems Programming Language](https://www.microsoft.com/en-us/msrc/blog/2019/07/we-need-a-safer-systems-programming-language/?utm_source=chatgpt.com)
- [Google – Android Memory Safety Progress, 2024](https://security.googleblog.com/2024/09/?utm_source=chatgpt.com)
- [CISA – Memory Safety Advisory](https://www.cisa.gov/sites/default/files/2023-12/CSAC_TAC_Recommendations-Memory-Safety_Final_20231205_508.pdf?utm_source=chatgpt.com#page=1)

My view: **Fusion should aim to be memory-safe, concurrency-safe and security-conscious by default.** That would be a much stronger design goal than simply creating another language with Rust-style ownership.