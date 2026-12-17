"""Java OOP Curriculum Data - Part 1 (Topics 1 to 21: Modules 1, 2, and start of 3)."""

MODULES_DATA = [
    {
        "number": 1,
        "slug": "introduction-to-oop",
        "title": "Module 1 – Introduction to Object-Oriented Programming",
        "description": "Understand why OOP exists, how Java executes on the JVM, and how Java fundamentals model real-world systems.",
        "units": [
            ("Unit 1.1: Foundations of OOP", "Core paradigms, OOP pillars, and the Java platform architecture."),
            ("Unit 1.2: Java Building Blocks for OOP", "Types, memory references, control flow, methods, and object modeling."),
        ],
    },
    {
        "number": 2,
        "slug": "classes-and-objects",
        "title": "Module 2 – Classes and Objects",
        "description": "Master blueprints, heap memory allocation, constructors, static members, initialization order, and access control.",
        "units": [
            ("Unit 2.1: Class & Object Fundamentals", "Classes, fields, stack vs heap references, and constructors."),
            ("Unit 2.2: Members, Lifecycles & Modifiers", "The this keyword, static vs instance members, packages, and GC."),
        ],
    },
    {
        "number": 3,
        "slug": "inheritance",
        "title": "Module 3 – Inheritance",
        "description": "Build clean IS-A hierarchies, use super safely, avoid diamond ambiguity, and compare inheritance with composition.",
        "units": [
            ("Unit 3.1: Inheritance Fundamentals", "extends, inheritance types, diamond problem, and super."),
            ("Unit 3.2: Advanced Inheritance Mechanics", "Object root class, final, composition vs inheritance, and sealed classes."),
        ],
    },
    {
        "number": 4,
        "slug": "polymorphism",
        "title": "Module 4 – Polymorphism",
        "description": "Achieve flexible extensible designs using compile-time overloading and runtime dynamic method dispatch.",
        "units": [
            ("Unit 4.1: Compile-Time Polymorphism", "Polymorphism overview, method overloading, and overload resolution."),
            ("Unit 4.2: Runtime Polymorphism", "Method overriding, dynamic dispatch, casting, covariant returns, and collections."),
        ],
    },
    {
        "number": 5,
        "slug": "abstraction-and-encapsulation",
        "title": "Module 5 – Abstraction and Encapsulation",
        "description": "Protect invariants through encapsulation and immutability, and design clean contracts with abstract classes and interfaces.",
        "units": [
            ("Unit 5.1: Encapsulation & Data Protection", "Data hiding, validation, defensive copying, and Java records."),
            ("Unit 5.2: Abstraction via Abstract Classes & Interfaces", "Abstract classes, interfaces, default/static/private methods, and design trade-offs."),
        ],
    },
]


def _exp(defn, purpose, why, how, comps, syntax, rules, adv, lim, apps):
    return {
        "definition": defn,
        "purpose": purpose,
        "why_needed": why,
        "how_it_works": how,
        "components": comps,
        "syntax": syntax,
        "rules": rules,
        "advantages": adv,
        "limitations": lim,
        "applications": apps,
    }


TOPICS_PART_1 = [
    {
        "number": 1,
        "module_number": 1,
        "unit_title": "Unit 1.1: Foundations of OOP",
        "slug": "procedural-vs-object-oriented-programming",
        "title": "Procedural vs. Object-Oriented Programming",
        "estimated_minutes": 15,
        "story_text": "Imagine running a growing university library using one giant notebook where anyone can erase or rewrite book counts directly. At first, a few simple procedures work fine. Soon, staff accidentally overwrite due dates, and changing the fee rule forces edits across twenty pages. Switching to individual Book cards—each holding its own status and rules—makes the library reliable and easy to scale.",
        "intro_text": "Software engineering evolved from procedural scripts to Object-Oriented Programming (OOP) to manage growing complexity. While procedural code separates data and functions, OOP bundles state and behavior together inside self-contained objects.",
        "explanation": _exp(
            "Procedural programming organizes a program as a sequence of step-by-step functions operating on shared data, whereas OOP organizes software around objects that combine data (fields) and behavior (methods).",
            "To help developers structure large applications into modular, maintainable, and safer components.",
            "In large procedural codebases, global variables can be modified unexpectedly by any function, making bugs difficult to isolate.",
            "OOP groups related variables and operations into a class template. External code interacts with an object through controlled methods rather than mutating raw data directly.",
            ["Procedures / Functions (Action-centric)", "Objects / Classes (Entity-centric)", "State (Fields)", "Behavior (Methods)"],
            "class BankAccount {\n    private double balance;\n    void deposit(double amount) { balance += amount; }\n}",
            ["Procedural follows top-down decomposition.", "OOP models domain entities and their interactions.", "Data hiding prevents accidental corruption of shared state."],
            ["Easier to maintain and extend large codebases.", "Clear ownership of data and validation rules.", "Encourages code reuse across teams."],
            ["Slightly higher initial design overhead for tiny scripts.", "Requires thoughtful domain modeling upfront."],
            ["Banking and fintech ledgers", "Enterprise ERP systems", "Desktop GUI frameworks and games"],
        ),
        "diagram_caption": "Side-by-side comparison of shared-data procedural flow versus encapsulated OOP objects.",
        "example_code": """public class Main {
    static class BankAccount {
        private String owner;
        private double balance;

        BankAccount(String owner, double initialBalance) {
            this.owner = owner;
            this.balance = initialBalance;
        }

        void deposit(double amount) {
            if (amount > 0) {
                balance += amount;
            }
        }

        void printSummary() {
            System.out.println(owner + " Balance: $" + balance);
        }
    }

    public static void main(String[] args) {
        BankAccount acc = new BankAccount("Aarav", 500.0);
        acc.deposit(250.0);
        acc.printSummary();
    }
}""",
        "example_explanation": [
            {"line": "private double balance;", "explanation": "Protects account balance inside the object instead of exposing a global variable."},
            {"line": "void deposit(double amount)", "explanation": "Bundles validation logic directly with the balance data it updates."},
            {"line": "BankAccount acc = new BankAccount(\"Aarav\", 500.0);", "explanation": "Creates a self-contained BankAccount object with its own independent state."},
        ],
        "example_output": "Aarav Balance: $750.0",
        "real_world_app": "Core banking APIs model each customer account as an object so transaction validation cannot be bypassed.",
        "practice": {
            "beginner": "Identify three real-world entities in a hospital and list two attributes and two behaviors for each.",
            "intermediate": "Refactor a procedural fee calculation into a StudentFee class with a payFee(double) method.",
            "advanced": "Explain why global state in a 50,000-line procedural C program increases regression risk compared to encapsulated Java classes.",
        },
        "starter_code": """public class Main {
    public static void main(String[] args) {
        System.out.println("OOP bundles state and behavior!");
    }
}""",
        "questions": [
            ("mcq", "beginner", "What is the primary unit of organization in Object-Oriented Programming?", None, None, "OOP organizes software around objects combining state and behavior.", [("Functions only", False), ("Objects and classes", True), ("Global arrays", False), ("Goto labels", False)]),
            ("true_false", "beginner", "In OOP, an object bundles both data (fields) and behavior (methods).", None, None, "Bundling state and behavior is fundamental to OOP.", [("True", True), ("False", False)]),
            ("output_prediction", "intermediate", "What does the following Java program print?", "public class Main {\n  static class Counter { int n = 5; void inc() { n += 2; } }\n  public static void main(String[] a) { Counter c = new Counter(); c.inc(); System.out.println(c.n); }\n}", "7", "c.n starts at 5 and inc() adds 2, resulting in 7.", []),
            ("code_correction", "intermediate", "Fix the keyword missing to declare a class named Order in Java: `___ Order { int id; }`", None, "class||KEYWORDS:class", "The `class` keyword defines a class in Java.", []),
            ("concept", "advanced", "State two advantages of OOP over procedural programming for large teams (mention 'encapsulation' or 'modularity' and 'maintenance').", None, "KEYWORDS:modularity||KEYWORDS:encapsulation||KEYWORDS:maintenance", "OOP improves modularity, protects data via encapsulation, and simplifies long-term maintenance.", []),
        ],
    },
    {
        "number": 2,
        "module_number": 1,
        "unit_title": "Unit 1.1: Foundations of OOP",
        "slug": "core-principles-of-oop",
        "title": "Core Principles of OOP (Four Pillars Overview)",
        "estimated_minutes": 18,
        "story_text": "Look at a modern smartphone: its battery and circuits are sealed behind a sleek glass case (Encapsulation). New Pro models inherit core phone features from the base model (Inheritance). Pressing the same Play button plays music, podcasts, or videos depending on the active app (Polymorphism). And you only tap icons without worrying about voltage signals (Abstraction).",
        "intro_text": "Every object-oriented language rests on four foundational pillars: Encapsulation, Inheritance, Polymorphism, and Abstraction. Understanding how they work together gives you a mental blueprint for clean Java architecture.",
        "explanation": _exp(
            "The four pillars of OOP are Encapsulation (data protection), Inheritance (hierarchical reuse), Polymorphism (many forms through a single interface), and Abstraction (exposing essential behavior while hiding complexity).",
            "To create software that is secure, reusable, extensible, and easy to reason about.",
            "Without these four principles, classes degenerate into disorganized data bags with duplicated code.",
            "Encapsulation guards fields with private access; Inheritance lets subclasses extend superclasses; Polymorphism dispatches overridden methods dynamically; Abstraction defines contracts via abstract classes and interfaces.",
            ["Encapsulation", "Inheritance", "Polymorphism", "Abstraction"],
            "interface Payable { void pay(double amt); }\nclass CardPay implements Payable { public void pay(double amt) { ... } }",
            ["Always protect internal invariants first (Encapsulation).", "Prefer shallow inheritance trees.", "Code to abstractions (interfaces) rather than concrete implementations."],
            ["Cleaner separation of concerns.", "Reduced code duplication.", "Pluggable, testable components."],
            ["Over-engineering simple problems with excessive layers.", "Deep inheritance hierarchies can become rigid."],
            ["E-commerce checkout gateways", "Cloud SDKs", "Enterprise microservices"],
        ),
        "diagram_caption": "Visual overview of the Four Pillars of OOP and their primary responsibilities.",
        "example_code": """public class Main {
    interface Notifier {
        void send(String msg); // Abstraction
    }

    static class BaseAlert {
        private String sender = "OOPsVerse"; // Encapsulation
        public String getSender() { return sender; }
    }

    static class EmailAlert extends BaseAlert implements Notifier { // Inheritance
        @Override
        public void send(String msg) { // Polymorphism
            System.out.println("[" + getSender() + " Email] " + msg);
        }
    }

    public static void main(String[] args) {
        Notifier n = new EmailAlert();
        n.send("Welcome to OOP!");
    }
}""",
        "example_explanation": [
            {"line": "interface Notifier", "explanation": "Abstraction: declares what a Notifier does without dictating how."},
            {"line": "private String sender", "explanation": "Encapsulation: hides internal field and exposes read access via getSender()."},
            {"line": "extends BaseAlert", "explanation": "Inheritance: reuses getSender() from BaseAlert."},
            {"line": "Notifier n = new EmailAlert(); n.send(...);", "explanation": "Polymorphism: invokes EmailAlert's implementation through the Notifier type."},
        ],
        "example_output": "[OOPsVerse Email] Welcome to OOP!",
        "real_world_app": "Notification systems in web apps add SMS, Push, or Slack channels without changing core business workflows.",
        "practice": {
            "beginner": "Match each OOP pillar to a real-world analogy (ATM machine, vehicle family, universal remote, locked safe).",
            "intermediate": "Add an SmsAlert class implementing Notifier in the example and invoke both from a Notifier[] array.",
            "advanced": "Design a payment processor outline demonstrating all four pillars together.",
        },
        "starter_code": """public class Main {
    public static void main(String[] args) {
        System.out.println("Four Pillars: Encapsulation, Inheritance, Polymorphism, Abstraction");
    }
}""",
        "questions": [
            ("mcq", "beginner", "Which OOP pillar focuses on hiding internal fields and exposing controlled methods?", None, None, "Encapsulation hides internal state behind controlled methods.", [("Polymorphism", False), ("Encapsulation", True), ("Inheritance", False), ("Compilation", False)]),
            ("true_false", "beginner", "Polymorphism allows one interface or parent reference to trigger different behaviors at runtime.", None, None, "Runtime method overriding enables polymorphic dispatch.", [("True", True), ("False", False)]),
            ("output_prediction", "intermediate", "What is printed?", "public class Main {\n  static class A { void hi(){ System.out.print(\"A\"); } }\n  static class B extends A { void hi(){ System.out.print(\"B\"); } }\n  public static void main(String[] args){ A obj = new B(); obj.hi(); }\n}", "B", "The actual object is B, so B.hi() runs.", []),
            ("concept", "intermediate", "Name the four pillars of OOP.", None, "KEYWORDS:encapsulation,inheritance,polymorphism,abstraction", "The four pillars are Encapsulation, Inheritance, Polymorphism, and Abstraction.", []),
            ("code_correction", "advanced", "Which keyword lets a subclass inherit from a class in Java?", None, "extends||KEYWORDS:extends", "Java uses `extends` for class inheritance.", []),
        ],
    },
    {
        "number": 3,
        "module_number": 1,
        "unit_title": "Unit 1.1: Foundations of OOP",
        "slug": "history-evolution-java-jvm-jre-jdk",
        "title": "History and Evolution of Java & Platform Independence (JVM, JRE, JDK)",
        "estimated_minutes": 15,
        "story_text": "In 1991, James Gosling's team at Sun Microsystems needed a language for smart appliances running on completely different chips. Recompiling C++ for every processor was painful. Their breakthrough was compiling Java once into universal bytecode and letting a small Virtual Machine on each device translate it—giving birth to 'Write Once, Run Anywhere'.",
        "intro_text": "Java's enduring popularity comes from its platform independence, automatic memory management, and strong type safety. Understanding how JDK, JRE, and JVM fit together clarifies how Java runs identically on Windows, Linux, and macOS.",
        "explanation": _exp(
            "JDK (Java Development Kit) provides developer tools like javac; JRE (Java Runtime Environment) supplies standard libraries and the runtime; JVM (Java Virtual Machine) executes compiled .class bytecode on the host OS.",
            "To decouple Java source code from specific hardware architectures.",
            "Native binaries compiled for Windows x86 cannot run directly on Linux ARM without recompilation.",
            "javac compiles .java files into platform-neutral .class bytecode. The JVM loads, verifies, interprets, and JIT-compiles that bytecode for the underlying CPU.",
            ["JDK = JRE + Compiler/Debugger Tools", "JRE = JVM + Standard Class Libraries", "JVM = Bytecode Loader + Verifier + JIT Engine + GC"],
            "javac HelloWorld.java\njava HelloWorld",
            ["Bytecode is platform-independent.", "The JVM itself is platform-specific (one installer per OS).", "JDK is required to compile; JRE/JVM is required to run."],
            ["Write Once, Run Anywhere (WORA).", "Built-in security sandbox and bytecode verification.", "High performance via Just-In-Time (JIT) compilation."],
            ["JVM startup memory overhead compared to native C binaries.", "Requires a compatible JVM installed on target environment."],
            ["Backend web services (Spring Boot)", "Android ecosystem", "Big data engines (Hadoop, Kafka)"],
        ),
        "diagram_caption": "Layered relationship between JDK, JRE, and JVM.",
        "example_code": """public class Main {
    public static void main(String[] args) {
        System.out.println("Java Version: " + System.getProperty("java.version"));
        System.out.println("OS Name: " + System.getProperty("os.name"));
        System.out.println("JVM Name: " + System.getProperty("java.vm.name"));
    }
}""",
        "example_explanation": [
            {"line": "System.getProperty(\"java.version\")", "explanation": "Queries the active JVM runtime version at execution time."},
            {"line": "System.getProperty(\"os.name\")", "explanation": "Shows the host operating system beneath the platform-independent bytecode."},
        ],
        "example_output": "Java Version: 17.x\nOS Name: Linux\nJVM Name: OpenJDK 64-Bit Server VM",
        "real_world_app": "Developers build Java apps on Windows/macOS laptops and deploy the exact same JAR artifact onto Linux cloud servers.",
        "practice": {
            "beginner": "Explain the difference between JDK, JRE, and JVM in one sentence each.",
            "intermediate": "Print java.vendor and os.arch using System.getProperty inside main().",
            "advanced": "Describe why bytecode is portable even though each OS needs its own JVM binary.",
        },
        "starter_code": """public class Main {
    public static void main(String[] args) {
        System.out.println(System.getProperty("java.version"));
    }
}""",
        "questions": [
            ("mcq", "beginner", "Which component translates Java bytecode into native machine instructions at runtime?", None, None, "The JVM executes and JIT-compiles bytecode.", [("javac", False), ("JVM", True), ("HTML", False), ("Maven", False)]),
            ("true_false", "beginner", "The JDK includes the compiler (javac) as well as the JRE.", None, None, "JDK = JRE + development tools.", [("True", True), ("False", False)]),
            ("mcq", "intermediate", "What file extension does javac produce after compiling a .java file?", None, None, "javac produces .class bytecode files.", [(".exe", False), (".class", True), (".py", False), (".obj", False)]),
            ("concept", "intermediate", "What does WORA stand for in Java?", None, "KEYWORDS:write,once,run,anywhere", "Write Once, Run Anywhere.", []),
            ("code_correction", "advanced", "Complete the property call to read the Java version: `System.getProperty(\"___\")`", None, "java.version||KEYWORDS:java.version", "`java.version` returns the running Java version.", []),
        ],
    },
    {
        "number": 4,
        "module_number": 1,
        "unit_title": "Unit 1.1: Foundations of OOP",
        "slug": "anatomy-of-java-program-bytecode",
        "title": "Anatomy of a Java Program & Bytecode Execution",
        "estimated_minutes": 14,
        "story_text": "Before a theater play begins, actors need a script, a director checks for errors, and the stage crew knows exactly which curtain opens first. In Java, your .java file is the script, javac is the director catching typos early, and `public static void main(String[] args)` is the opening cue the JVM looks for.",
        "intro_text": "Every standalone Java application follows a predictable structure: package declaration, imports, a class body, and the `main` entry-point method. Knowing each piece helps you diagnose compilation vs runtime errors quickly.",
        "explanation": _exp(
            "A Java program consists of classes containing methods and fields, compiled by javac into bytecode and launched by the JVM starting at `public static void main(String[] args)`.",
            "To provide a standardized, strongly typed entry point and compilation pipeline.",
            "Beginners frequently confuse compile-time syntax errors with runtime exceptions; understanding the pipeline separates them cleanly.",
            "1) Write source in ClassName.java. 2) javac validates syntax and types, emitting ClassName.class. 3) ClassLoader loads bytecode. 4) Bytecode Verifier checks safety. 5) JVM invokes main().",
            ["package & import statements", "public class declaration", "main(String[] args) entry method", "Statements ending with ;"],
            "public class Main {\n    public static void main(String[] args) {\n        System.out.println(\"Hello!\");\n    }\n}",
            ["A public class name MUST match its filename (Main -> Main.java).", "main must be public, static, void, and accept String[].", "Java is case-sensitive."],
            ["Catches type mismatches before running.", "Clear, predictable entry point."],
            ["More verbose than scripting languages for one-line programs."],
            ["CLI utilities", "Microservice entry points", "Automated test runners"],
        ),
        "diagram_caption": "Step-by-step Java source compilation and JVM execution pipeline.",
        "example_code": """public class Main {
    public static void main(String[] args) {
        String course = "OOPsVerse";
        System.out.println("Welcome to " + course + "!");
        System.out.println("Arguments received: " + args.length);
    }
}""",
        "example_explanation": [
            {"line": "public class Main", "explanation": "Declares the top-level class matching Main.java."},
            {"line": "public static void main(String[] args)", "explanation": "Static entry point invoked by the JVM without creating an instance first."},
            {"line": "args.length", "explanation": "Reads the count of command-line arguments passed at launch."},
        ],
        "example_output": "Welcome to OOPsVerse!\nArguments received: 0",
        "real_world_app": "Every Spring Boot service starts from a `main` method that boots the web server.",
        "practice": {
            "beginner": "Write a Java program that prints your name and department on two lines.",
            "intermediate": "Remove `static` from main() in the compiler and observe the exact JVM error.",
            "advanced": "Explain why `main` must be `public` and `static` for the JVM launcher.",
        },
        "starter_code": """public class Main {
    public static void main(String[] args) {
        System.out.println("Hello, Java Bytecode!");
    }
}""",
        "questions": [
            ("mcq", "beginner", "Which exact method signature serves as the standard Java application entry point?", None, None, "The JVM looks for public static void main(String[] args).", [("public void start()", False), ("public static void main(String[] args)", True), ("static int main()", False), ("private static void main()", False)]),
            ("true_false", "beginner", "In Java, a `public class Student` must be saved in a file named `Student.java`.", None, None, "Java requires public top-level class names to match the filename.", [("True", True), ("False", False)]),
            ("output_prediction", "intermediate", "What does `System.out.print(\"Hi\"); System.out.println(\"!\");` output?", None, "Hi!", "print stays on the same line, then println outputs ! and newline.", []),
            ("code_correction", "intermediate", "Fix the missing semicolon and keyword: `public static ___ main(String[] args) { System.out.println(\"OK\") }`", None, "KEYWORDS:void,;", "Add `void` return type and `;` at the end of println.", []),
            ("concept", "advanced", "Why is `main` declared `static` in Java?", None, "KEYWORDS:object||KEYWORDS:instance||KEYWORDS:jvm", "So the JVM can invoke main directly on the class without instantiating an object first.", []),
        ],
    },
    {
        "number": 5,
        "module_number": 1,
        "unit_title": "Unit 1.2: Java Building Blocks for OOP",
        "slug": "primitive-data-types-variables-casting",
        "title": "Primitive Data Types, Variables, and Type Casting",
        "estimated_minutes": 16,
        "story_text": "Think of packing for a trip: you use small pouches for coins, medium boxes for shoes, and large suitcases for coats. Java uses 8 primitive types with fixed memory sizes so numbers, characters, and booleans fit cleanly without wasting bytes.",
        "intro_text": "Java is statically typed—every variable has a declared type checked at compile time. Knowing the 8 primitive types and how widening vs narrowing casting behaves prevents subtle precision loss and overflow bugs.",
        "explanation": _exp(
            "Java defines 8 primitive types (byte, short, int, long, float, double, char, boolean) that hold raw values directly, plus widening (automatic) and narrowing (explicit) type conversions.",
            "To guarantee predictable memory footprint, arithmetic precision, and compile-time type safety.",
            "Assigning a decimal double to an integer without thinking truncates data unless explicitly cast.",
            "Widening converts smaller types to larger types automatically (int -> long -> double). Narrowing requires an explicit cast operator `(targetType)` because data may be truncated.",
            ["Integer types: byte, short, int, long", "Floating types: float, double", "Character: char (16-bit Unicode)", "Boolean: boolean (true/false)"],
            "int count = 42;\ndouble exact = count; // widening\nint rounded = (int) 9.87; // narrowing -> 9",
            ["long literals end with L; float literals end with f.", "boolean cannot be cast to or from int in Java.", "Narrowing can truncate decimals or overflow."],
            ["Fast CPU operations with zero heap allocation.", "Compile-time error detection."],
            ["Primitives cannot be null and cannot be used directly as generic type parameters (e.g. List<int> is invalid; use Integer)."],
            ["Financial counters (long cents)", "Sensor telemetry", "Game physics calculations"],
        ),
        "diagram_caption": "Java's 8 primitive types alongside automatic widening and explicit narrowing casting.",
        "example_code": """public class Main {
    public static void main(String[] args) {
        int students = 120;
        double average = students; // automatic widening
        double rawScore = 89.75;
        int truncatedScore = (int) rawScore; // explicit narrowing
        boolean passed = truncatedScore >= 50;

        System.out.println("Widened: " + average);
        System.out.println("Narrowed: " + truncatedScore);
        System.out.println("Passed: " + passed);
    }
}""",
        "example_explanation": [
            {"line": "double average = students;", "explanation": "Widening conversion from 32-bit int to 64-bit double happens automatically."},
            {"line": "int truncatedScore = (int) rawScore;", "explanation": "Explicit cast drops the fractional .75 without rounding."},
        ],
        "example_output": "Widened: 120.0\nNarrowed: 89\nPassed: true",
        "real_world_app": "E-commerce systems avoid floating-point rounding drift by storing money in `long` minor units (paise/cents).",
        "practice": {
            "beginner": "Declare one variable of each of the 8 primitive types and print them.",
            "intermediate": "Test what happens when you cast `double x = 130.9` to `byte` and explain the wrap-around.",
            "advanced": "Explain why `(int) (0.1 + 0.2)` vs BigDecimal matters in banking calculations.",
        },
        "starter_code": """public class Main {
    public static void main(String[] args) {
        double price = 99.95;
        int whole = (int) price;
        System.out.println(whole);
    }
}""",
        "questions": [
            ("mcq", "beginner", "How many primitive data types exist in Java?", None, None, "Java has exactly 8 primitive types.", [("6", False), ("8", True), ("10", False), ("12", False)]),
            ("true_false", "beginner", "In Java, you can cast an `int` value `1` directly to `boolean` using `(boolean) 1`.", None, None, "Java strictly forbids casting between boolean and numeric types.", [("True", False), ("False", True)]),
            ("output_prediction", "intermediate", "What is printed by `double d = 7 / 2; System.out.println(d);`?", None, "3.0", "7 / 2 performs integer division yielding 3, which is then widened to 3.0.", []),
            ("code_correction", "intermediate", "Fix the declaration so it compiles: `float rate = 4.5;`", None, "4.5f||KEYWORDS:4.5f", "Floating-point literals default to double; append `f` (`4.5f`) or cast.", []),
            ("concept", "advanced", "Why does Java require an explicit cast when converting `double` to `int`?", None, "KEYWORDS:precision||KEYWORDS:truncat||KEYWORDS:data", "Because narrowing may lose precision or range, so the programmer must acknowledge it explicitly.", []),
        ],
    },
    {
        "number": 6,
        "module_number": 1,
        "unit_title": "Unit 1.2: Java Building Blocks for OOP",
        "slug": "reference-types-strings-arrays",
        "title": "Reference Types, Strings, and Arrays in Java",
        "estimated_minutes": 16,
        "story_text": "When you save a friend's address on a sticky note, the note isn't the house—it just points to where the house sits. In Java, primitives hold values directly in the note, whereas reference variables (like String and arrays) hold the memory address pointing to the actual object on the Heap.",
        "intro_text": "Reference types bridge primitive variables and full OOP objects. Understanding how `String` immutability, the String Pool, and `==` vs `.equals()` work prevents some of the most common Java beginner bugs.",
        "explanation": _exp(
            "Reference types store memory addresses pointing to objects allocated on the JVM Heap. Arrays are fixed-size indexed objects, and `String` is an immutable character sequence class.",
            "To represent structured collections and text efficiently without copying large payloads on every assignment.",
            "Comparing two Strings with `==` checks reference equality (same address) rather than character content.",
            "String literals are interned in the String Pool for reuse. Using `new String(...)` creates a distinct Heap object. Always compare String content using `.equals()`.",
            ["Reference variable (Stack)", "Heap Object / Array", "String Pool", ".equals() vs =="],
            "String a = \"Java\";\nString b = new String(\"Java\");\nboolean sameText = a.equals(b); // true\nint[] scores = {90, 85, 95};",
            ["Strings are immutable: concat/replace return a new String.", "Arrays have fixed length (`arr.length`) once created.", "Dereferencing a `null` reference throws NullPointerException."],
            ["String Pool saves memory for repeated literals.", "O(1) random access in arrays."],
            ["Fixed array length requires creating a new array or using ArrayList to grow."],
            ["Parsing user input", "Storing fixed lookup tables", "Building immutable identifiers"],
        ),
        "diagram_caption": "Stack reference variables pointing to the String Pool and Heap Array objects.",
        "example_code": """public class Main {
    public static void main(String[] args) {
        String s1 = "OOPsVerse";
        String s2 = new String("OOPsVerse");
        System.out.println("== comparison: " + (s1 == s2));
        System.out.println(".equals() comparison: " + s1.equals(s2));

        int[] marks = {88, 92, 79};
        int sum = 0;
        for (int m : marks) {
            sum += m;
        }
        System.out.println("Average mark: " + (sum / (double) marks.length));
    }
}""",
        "example_explanation": [
            {"line": "s1 == s2", "explanation": "False because s1 points to the String Pool literal while s2 points to a new Heap String."},
            {"line": "s1.equals(s2)", "explanation": "True because .equals() compares the actual character contents."},
            {"line": "for (int m : marks)", "explanation": "Enhanced for-each loop iterates cleanly over every array element."},
        ],
        "example_output": "== comparison: false\n.equals() comparison: true\nAverage mark: 86.33333333333333",
        "real_world_app": "Authentication systems always use `.equals()` (or constant-time comparison) rather than `==` when checking strings.",
        "practice": {
            "beginner": "Create a String[] array of 4 OOP concepts and print them with their index.",
            "intermediate": "Show why `String s = \"hi\"; s.toUpperCase();` does not change `s` unless reassigned.",
            "advanced": "Explain why String immutability is important for security (e.g., database URLs, class loading) and HashMap keys.",
        },
        "starter_code": """public class Main {
    public static void main(String[] args) {
        String a = "Java";
        String b = new String("Java");
        System.out.println(a.equals(b));
    }
}""",
        "questions": [
            ("mcq", "beginner", "Which method should always be used to compare the text content of two Java Strings?", None, None, "`.equals()` compares character content whereas `==` compares object references.", [("==", False), (".equals()", True), ("!=", False), (".length()", False)]),
            ("true_false", "beginner", "A Java `String` object can be modified in place after creation.", None, None, "Strings in Java are immutable.", [("True", False), ("False", True)]),
            ("output_prediction", "intermediate", "What is printed?", "public class Main {\n  public static void main(String[] a) {\n    String x = \"oop\"; x.toUpperCase();\n    System.out.println(x);\n  }\n}", "oop", "toUpperCase() returns a new String and leaves x unchanged because Strings are immutable.", []),
            ("code_correction", "intermediate", "Fix the array length property typo: `int n = scores.length();`", None, "scores.length||KEYWORDS:scores.length", "Array length is a field (`scores.length`), not a method (`length()`).", []),
            ("concept", "advanced", "What exception occurs if you call `.length()` on a String variable set to `null`?", None, "NullPointerException||KEYWORDS:nullpointerexception", "Calling a method on a null reference throws NullPointerException.", []),
        ],
    },
    {
        "number": 7,
        "module_number": 1,
        "unit_title": "Unit 1.2: Java Building Blocks for OOP",
        "slug": "control-flow-and-methods-in-java",
        "title": "Control Flow & Methods in Java",
        "estimated_minutes": 15,
        "story_text": "Think of a vending machine controller: it checks if you inserted enough money (if/else), selects the item slot (switch), dispenses multiple coins in change (loops), and packages each sub-task into labeled buttons (methods) so the logic isn't repeated twenty times.",
        "intro_text": "Control flow directs which statements execute, while methods break logic into reusable named blocks. Understanding Java's pass-by-value semantics—even for object references—is critical before writing class behaviors.",
        "explanation": _exp(
            "Control flow statements (`if/else`, `switch`, `for`, `while`, `do-while`) steer execution paths, while methods encapsulate reusable computations with parameters and return types.",
            "To eliminate duplicated logic and express decision-making clearly.",
            "Repeating calculations inline makes code fragile; extracting a method creates one single source of truth.",
            "Every method call pushes a stack frame holding local variables and parameter copies. Java is strictly pass-by-value: for primitives it copies the number; for objects it copies the reference address.",
            ["Branching: if / else / switch", "Loops: for / enhanced-for / while", "Method signature: modifiers + returnType + name(params)", "Stack frame & pass-by-value"],
            "static double calculateGrade(int score) {\n    if (score >= 90) return 4.0;\n    return 3.0;\n}",
            ["Non-void methods must return a compatible value on all paths.", "Java passes all arguments by value (reference copies for objects).", "Use `break` in classic switch cases to prevent fall-through."],
            ["Improves readability and unit testability.", "Reduces copy-paste defects."],
            ["Deeply nested if-else blocks reduce clarity; prefer early returns."],
            ["Input validation helpers", "Grading & scoring pipelines", "Pagination and retry loops"],
        ),
        "diagram_caption": "Control flow decision, loop repetition, and method stack-frame return cycle.",
        "example_code": """public class Main {
    static String classifyGrade(int marks) {
        if (marks >= 85) return "Distinction";
        if (marks >= 60) return "First Class";
        if (marks >= 40) return "Pass";
        return "Needs Improvement";
    }

    public static void main(String[] args) {
        int[] scores = {92, 67, 38};
        for (int s : scores) {
            System.out.println(s + " -> " + classifyGrade(s));
        }
    }
}""",
        "example_explanation": [
            {"line": "if (marks >= 85) return \"Distinction\";", "explanation": "Uses clean early returns instead of deep nested else blocks."},
            {"line": "classifyGrade(s)", "explanation": "Passes a copy of the integer value into a dedicated helper method."},
        ],
        "example_output": "92 -> Distinction\n67 -> First Class\n38 -> Needs Improvement",
        "real_world_app": "Quiz evaluation engines apply reusable grading methods consistently across thousands of submissions.",
        "practice": {
            "beginner": "Write a method `isEven(int n)` returning boolean and test it on 1..5.",
            "intermediate": "Use a Java switch expression to map semester numbers 1..4 to year names.",
            "advanced": "Demonstrate pass-by-value in Java by showing that reassigning a parameter reference inside a method does not change the caller's variable.",
        },
        "starter_code": """public class Main {
    static int square(int n) { return n * n; }
    public static void main(String[] args) {
        System.out.println(square(7));
    }
}""",
        "questions": [
            ("mcq", "beginner", "How are arguments passed to methods in Java?", None, None, "Java is strictly pass-by-value (even object references are copied by value).", [("Pass-by-reference for all types", False), ("Strictly pass-by-value", True), ("Pass-by-name", False), ("Global sharing", False)]),
            ("true_false", "beginner", "A method declared with `void` return type does not return a value to its caller.", None, None, "`void` means no return value.", [("True", True), ("False", False)]),
            ("output_prediction", "intermediate", "What is printed?", "public class Main {\n  static void bump(int x) { x = x + 10; }\n  public static void main(String[] a) { int n = 5; bump(n); System.out.println(n); }\n}", "5", "Because primitives are passed by value, changing x inside bump does not change n.", []),
            ("code_correction", "intermediate", "Fix the return type of a method returning `" + '"OK"' + "`: `static ___ status() { return \"OK\"; }`", None, "String||KEYWORDS:String", "Returning a string literal requires the `String` return type.", []),
            ("concept", "advanced", "Why do senior Java developers prefer early `return` statements over deeply nested `if/else` ladders?", None, "KEYWORDS:readability||KEYWORDS:nesting||KEYWORDS:clean", "Early returns flatten nesting, handle edge cases immediately, and improve readability.", []),
        ],
    },
    {
        "number": 8,
        "module_number": 1,
        "unit_title": "Unit 1.2: Java Building Blocks for OOP",
        "slug": "modeling-real-world-entities-as-objects",
        "title": "Modeling Real-World Entities as Software Objects",
        "estimated_minutes": 15,
        "story_text": "An architect sketching a hospital doesn't draw every brick—they identify Doctors, Patients, Appointments, and Prescriptions, noting what each knows and what each does. Object-oriented design begins the exact same way: translating nouns into classes and verbs into methods.",
        "intro_text": "Before writing Java syntax, great OOP developers perform domain modeling: identifying entities, separating essential state from noise, and assigning responsibilities cleanly.",
        "explanation": _exp(
            "Domain modeling is the process of mapping real-world concepts into cohesive software classes with well-defined attributes (state) and operations (behaviors).",
            "To bridge business requirements and clean, intuitive Java code.",
            "Poorly modeled classes mix unrelated responsibilities (e.g., a Student class computing SQL backups), creating brittle systems.",
            "Start with problem statements: nouns suggest candidate classes/fields, verbs suggest methods, and invariants determine what must be private.",
            ["Entity (Class)", "Attributes (State / Nouns)", "Responsibilities (Methods / Verbs)", "Collaborations (Object interactions)"],
            "class LibraryBook {\n    private String isbn;\n    private boolean borrowed;\n    void borrow() { ... }\n    void returnBook() { ... }\n}",
            ["Each class should have a single clear responsibility.", "Model only attributes relevant to the software domain.", "Keep state transitions inside the owning class."],
            ["Code mirrors real domain language.", "Easier onboarding for new developers."],
            ["Over-modeling speculative attributes that are never used (YAGNI)."],
            ["LMS platforms like OOPsVerse (Course, Module, Topic, QuizAttempt)", "Ride-hailing apps", "Hospital management"],
        ),
        "diagram_caption": "Translating a real-world Car entity into a cohesive Java class model.",
        "example_code": """public class Main {
    static class LibraryBook {
        private String title;
        private boolean issued;

        LibraryBook(String title) {
            this.title = title;
            this.issued = false;
        }

        void issueBook() {
            if (!issued) {
                issued = true;
                System.out.println("Issued: " + title);
            } else {
                System.out.println("Already issued: " + title);
            }
        }
    }

    public static void main(String[] args) {
        LibraryBook book = new LibraryBook("Effective Java");
        book.issueBook();
        book.issueBook();
    }
}""",
        "example_explanation": [
            {"line": "private boolean issued;", "explanation": "Captures the real-world availability state of the book."},
            {"line": "void issueBook()", "explanation": "Enforces the business rule that an already-issued book cannot be issued twice."},
        ],
        "example_output": "Issued: Effective Java\nAlready issued: Effective Java",
        "real_world_app": "Library & inventory systems enforce stock/availability rules right inside entity methods.",
        "practice": {
            "beginner": "List 3 fields and 2 methods for a `Course` entity in OOPsVerse.",
            "intermediate": "Extend LibraryBook with a `returnBook()` method that resets `issued` to false.",
            "advanced": "Model an `Order` and `OrderItem` collaboration where `Order.calculateTotal()` sums item subtotals.",
        },
        "starter_code": """public class Main {
    public static void main(String[] args) {
        System.out.println("Nouns -> Classes, Verbs -> Methods");
    }
}""",
        "questions": [
            ("mcq", "beginner", "In domain modeling, real-world nouns typically correspond to:", None, None, "Nouns identify candidate classes and attributes; verbs identify methods.", [("Loops", False), ("Classes and attributes", True), ("Operators", False), ("Packages only", False)]),
            ("true_false", "beginner", "A good software model includes every single physical detail of an entity even if the application never uses it.", None, None, "Only domain-relevant attributes should be modeled.", [("True", False), ("False", True)]),
            ("output_prediction", "intermediate", "In the LibraryBook example, if `issueBook()` is called twice on the same object, what is the second line printed?", None, "Already issued: Effective Java", "After the first call sets issued=true, the second call hits the else branch.", []),
            ("concept", "intermediate", "What do verbs in a problem description usually map to in OOP?", None, "methods||KEYWORDS:method", "Verbs describe actions/behaviors, which map to methods.", []),
            ("practical_coding", "advanced", "Write a method signature for returning a borrowed book in `LibraryBook`: `void ___()`", None, "returnBook||KEYWORDS:returnBook", "A clear verb-phrase method like `returnBook()` captures the domain action.", []),
        ],
    },
    {
        "number": 9,
        "module_number": 2,
        "unit_title": "Unit 2.1: Class & Object Fundamentals",
        "slug": "defining-classes-and-creating-objects",
        "title": "Defining Classes and Creating Objects (`new` keyword)",
        "estimated_minutes": 15,
        "story_text": "An architectural blueprint for a house can sit on a desk forever without anyone being able to live in it. Only when builders construct actual houses from that blueprint do families move in—and painting House #1 blue doesn't turn House #2 blue. In Java, a class is the blueprint, and `new` builds each independent object.",
        "intro_text": "Classes and objects are the building blocks of every Java program. A class defines the structure and capabilities; an object is a concrete runtime instance created with the `new` operator.",
        "explanation": _exp(
            "A class is a user-defined blueprint specifying fields and methods. An object is a runtime instance allocated on the Heap using the `new` keyword.",
            "To create reusable templates from which multiple independent instances can be instantiated.",
            "Without classes, you would need separate variables for every single student, product, or account.",
            "`new ClassName()` allocates memory on the Heap, initializes fields, invokes the constructor, and returns a reference stored in your variable.",
            ["Class declaration", "Object reference variable", "The `new` operator", "Dot operator (.) for member access"],
            "Student s1 = new Student();\ns1.name = \"Priya\";\ns1.study();",
            ["A class occupies no instance memory until `new` is called.", "Each object maintains its own copy of instance fields.", "Use the dot operator `.` to invoke methods on an object."],
            ["Instantiate unlimited independent objects from one class.", "Clean modular code."],
            ["Creating unnecessary objects inside tight loops increases GC pressure."],
            ["User sessions", "Shopping cart items", "UI widgets"],
        ),
        "diagram_caption": "Pipeline from Class blueprint through `new` allocation to an independent Object reference.",
        "example_code": """public class Main {
    static class Car {
        String model;
        int speed;

        void accelerate(int delta) {
            speed += delta;
            System.out.println(model + " speed: " + speed + " km/h");
        }
    }

    public static void main(String[] args) {
        Car c1 = new Car();
        c1.model = "Sedan";
        Car c2 = new Car();
        c2.model = "SUV";

        c1.accelerate(40);
        c2.accelerate(65);
    }
}""",
        "example_explanation": [
            {"line": "Car c1 = new Car();", "explanation": "Allocates a new Car object on the Heap and binds reference c1 to it."},
            {"line": "c1.accelerate(40);", "explanation": "Updates c1's speed without affecting c2's speed."},
        ],
        "example_output": "Sedan speed: 40 km/h\nSUV speed: 65 km/h",
        "real_world_app": "Every player spawned in a multiplayer game is an independent object instantiated from a `Player` class.",
        "practice": {
            "beginner": "Create a `Laptop` class with `brand` and `ramGb` and instantiate two laptops.",
            "intermediate": "Add a `brake(int delta)` method to `Car` that never drops speed below 0.",
            "advanced": "Explain the difference between declaring `Car c;` and initializing `c = new Car();`.",
        },
        "starter_code": """public class Main {
    static class Dog {
        String name;
        void bark() { System.out.println(name + ": Woof!"); }
    }
    public static void main(String[] args) {
        Dog d = new Dog();
        d.name = "Rex";
        d.bark();
    }
}""",
        "questions": [
            ("mcq", "beginner", "Which Java operator allocates memory for a new object on the Heap?", None, None, "The `new` keyword instantiates objects.", [("alloc", False), ("new", True), ("create", False), ("class", False)]),
            ("true_false", "beginner", "Modifying an instance field on object `a` automatically changes the same instance field on a separate object `b`.", None, None, "Each object has its own independent instance fields.", [("True", False), ("False", True)]),
            ("output_prediction", "intermediate", "What is printed?", "public class Main {\n  static class Box { int w = 2; }\n  public static void main(String[] a) { Box b1 = new Box(); Box b2 = new Box(); b1.w = 9; System.out.println(b2.w); }\n}", "2", "b2 is a separate object whose w remains 2.", []),
            ("code_correction", "intermediate", "Fix the object instantiation: `Car c = Car();`", None, "new Car()||KEYWORDS:new", "Missing the `new` keyword before `Car()`.", []),
            ("concept", "advanced", "What happens if you declare `Car c = null;` and immediately call `c.accelerate(10)`?", None, "NullPointerException||KEYWORDS:nullpointerexception", "Invoking an instance method on null throws NullPointerException.", []),
        ],
    },
    {
        "number": 10,
        "module_number": 2,
        "unit_title": "Unit 2.1: Class & Object Fundamentals",
        "slug": "instance-variables-local-variables-defaults",
        "title": "Instance Variables, Local Variables, and Default Values",
        "estimated_minutes": 14,
        "story_text": "Hotel rooms come stocked with standard defaults—towels and soap are already placed when a room opens. Your personal backpack, however, starts empty; you can't pull out a charger you never packed. Similarly, Java gives instance variables default values automatically, while local variables must be explicitly initialized before use.",
        "intro_text": "Knowing where a variable lives, how long it survives, and whether Java initializes it automatically prevents frustrating compiler errors and subtle uninitialized-state bugs.",
        "explanation": _exp(
            "Instance variables belong to an object on the Heap and receive default values (`0`, `0.0`, `false`, `null`). Local variables live inside a method's Stack frame and have NO default values.",
            "To enforce deterministic local computations while guaranteeing newly created objects start in a defined memory state.",
            "Reading uninitialized stack memory in languages like C causes unpredictable garbage values; Java prevents this at compile time.",
            "When `new` allocates an object, the JVM zeroes out its heap memory (`0`/`false`/`null`). Inside methods, `javac` checks definite assignment before any local variable is read.",
            ["Instance variables (Heap, object lifetime)", "Local variables (Stack, method lifetime)", "Default values: 0, 0.0, '\\u0000', false, null"],
            "class Profile {\n    int score;      // defaults to 0\n    String bio;     // defaults to null\n    void test() {\n        int temp = 5; // MUST initialize local var\n    }\n}",
            ["Local variables cannot have access modifiers (`public`/`private`).", "Reading an uninitialized local variable fails compilation.", "Instance variables shadow-name local parameters unless `this.` is used."],
            ["Prevents reading garbage memory.", "Clear variable lifetime boundaries."],
            ["Relying on `null` defaults for reference fields can lead to NullPointerExceptions if constructors don't populate them."],
            ["DTOs and entity models", "Method-scoped temporary counters"],
        ),
        "diagram_caption": "Comparison of Heap instance variables (auto-defaulted) vs Stack local variables (must initialize).",
        "example_code": """public class Main {
    static class DefaultsDemo {
        int count;
        double balance;
        boolean active;
        String label;

        void show() {
            int localVal = 10; // Must be initialized before printing
            System.out.println("int=" + count + ", double=" + balance + ", boolean=" + active + ", String=" + label);
            System.out.println("localVal=" + localVal);
        }
    }

    public static void main(String[] args) {
        new DefaultsDemo().show();
    }
}""",
        "example_explanation": [
            {"line": "int count; double balance; boolean active; String label;", "explanation": "Instance fields receive JVM defaults automatically."},
            {"line": "int localVal = 10;", "explanation": "Local variable explicitly initialized so javac allows reading it."},
        ],
        "example_output": "int=0, double=0.0, boolean=false, String=null\nlocalVal=10",
        "real_world_app": "Entity classes initialize safe defaults (`active = true`, `attempts = 0`) so newly created database records are consistent.",
        "practice": {
            "beginner": "Predict the default values of `char`, `long`, and `String[]` instance fields.",
            "intermediate": "Try removing `= 10` from `localVal` in the compiler and observe the compiler error message.",
            "advanced": "Explain why `boolean` defaults to `false` rather than `true` in JVM design.",
        },
        "starter_code": """public class Main {
    int x;
    boolean flag;
    public static void main(String[] args) {
        Main m = new Main();
        System.out.println(m.x + " " + m.flag);
    }
}""",
        "questions": [
            ("mcq", "beginner", "What is the default value of an uninitialized `String` instance field in Java?", None, None, "All reference-type instance fields default to `null`.", [("\"\"", False), ("null", True), ("0", False), ("undefined", False)]),
            ("true_false", "beginner", "Java automatically assigns default value `0` to an uninitialized `int` local variable inside `main()`.", None, None, "Local variables do NOT receive default values and must be initialized before reading.", [("True", False), ("False", True)]),
            ("output_prediction", "intermediate", "What does `boolean b;` (an instance field) default to?", None, "false", "Boolean instance fields default to `false`.", []),
            ("code_correction", "intermediate", "Why won't `void f() { int k; System.out.println(k); }` compile? Fix the declaration of `k`.", None, "int k = 0;||KEYWORDS:=", "Local variable `k` is uninitialized; initialize it like `int k = 0;`.", []),
            ("concept", "advanced", "Where are local primitive variables stored vs instance variables of an object?", None, "KEYWORDS:stack,heap", "Local variables live in the Stack frame; instance variables live inside the object on the Heap.", []),
        ],
    },
    {
        "number": 11,
        "module_number": 2,
        "unit_title": "Unit 2.1: Class & Object Fundamentals",
        "slug": "memory-allocation-stack-vs-heap-references",
        "title": "Memory Allocation: Stack vs. Heap & Object References",
        "estimated_minutes": 17,
        "story_text": "Imagine a chef's kitchen: the small notepad in the chef's hand tracks the current step (Stack), while the large pantry holds all ingredients and dishes (Heap). Two sticky notes in the chef's hand can point to the exact same pot in the pantry—if you add salt through Note A, tasting through Note B tastes salty too!",
        "intro_text": "Understanding the JVM Stack and Heap makes object aliasing, method parameters, and NullPointerExceptions immediately clear. You'll stop guessing what `a = b` actually does in Java.",
        "explanation": _exp(
            "The JVM Stack stores per-thread method call frames, local primitives, and reference pointers. The Heap stores all objects and arrays shared across references.",
            "To separate short-lived execution frames from dynamically sized, longer-lived objects.",
            "Copying an object reference (`Book b2 = b1`) creates an alias to the SAME Heap object—not a clone.",
            "Each method invocation pushes a Stack frame and pops it automatically upon return. Objects remain on the Heap until no live Stack/static reference points to them.",
            ["Stack Frame (LIFO per thread)", "Heap Memory (Objects)", "Object Reference (Pointer)", "Aliasing (`b2 = b1`)"],
            "Book b1 = new Book(\"Java\");\nBook b2 = b1; // alias pointing to same Heap object\nb2.pages = 400; // b1.pages is now 400 too!",
            ["Assigning one reference variable to another copies the address, not the object.", "Stack frames are reclaimed immediately when a method returns.", "Heap objects are reclaimed asynchronously by the Garbage Collector."],
            ["Fast stack allocation for local primitives.", "Efficient passing of large objects via lightweight references."],
            ["Unintended aliasing can cause spooky action-at-a-distance mutations if objects aren't immutable or copied."],
            ["Debugging unexpected mutations", "Designing thread-safe code", "Tuning JVM memory (`-Xmx`)"],
        ),
        "diagram_caption": "Stack frames holding primitive values and shared references to a Heap object.",
        "example_code": """public class Main {
    static class Note {
        String text;
        Note(String text) { this.text = text; }
    }

    public static void main(String[] args) {
        Note n1 = new Note("Draft 1");
        Note n2 = n1; // Both references point to the same Heap object
        n2.text = "Final Version";

        System.out.println("n1.text = " + n1.text);
        System.out.println("Same reference? " + (n1 == n2));
    }
}""",
        "example_explanation": [
            {"line": "Note n2 = n1;", "explanation": "Copies the Heap memory address from n1 into n2; no second Note is created."},
            {"line": "n2.text = \"Final Version\";", "explanation": "Mutates the single shared Heap object, visible through both n1 and n2."},
        ],
        "example_output": "n1.text = Final Version\nSame reference? true",
        "real_world_app": "Understanding aliasing explains why passing a `List` into a helper method allows the helper to add items to the caller's list.",
        "practice": {
            "beginner": "Draw or trace what happens when `int a = 5; int b = a; b = 9;` vs two `Note` objects.",
            "intermediate": "Write a method `rename(Note n)` that updates `n.text` and verify it affects the caller, then try `n = new Note(...)` inside `rename`.",
            "advanced": "Explain why StackOverflowError happens during infinite recursion while OutOfMemoryError happens on the Heap.",
        },
        "starter_code": """public class Main {
    static class Box { int val = 1; }
    public static void main(String[] args) {
        Box a = new Box();
        Box b = a;
        b.val = 99;
        System.out.println(a.val);
    }
}""",
        "questions": [
            ("mcq", "beginner", "Where are Java objects created with `new` stored in memory?", None, None, "All objects created with `new` are allocated on the JVM Heap.", [("CPU Registers", False), ("JVM Heap", True), ("Stack Frame only", False), ("Disk Cache", False)]),
            ("true_false", "beginner", "Executing `Book b2 = b1;` creates a brand-new independent copy of the `Book` object on the Heap.", None, None, "It copies only the reference pointer, creating an alias to the same Heap object.", [("True", False), ("False", True)]),
            ("output_prediction", "intermediate", "What does this output?", "public class Main {\n  static class P { int x = 10; }\n  static void mod(P p) { p.x = 50; }\n  public static void main(String[] a){ P obj = new P(); mod(obj); System.out.println(obj.x); }\n}", "50", "The copied reference inside mod() points to the same Heap object, mutating obj.x to 50.", []),
            ("output_prediction", "advanced", "What does this output?", "public class Main {\n  static class P { int x = 10; }\n  static void swap(P p) { p = new P(); p.x = 99; }\n  public static void main(String[] a){ P obj = new P(); swap(obj); System.out.println(obj.x); }\n}", "10", "Reassigning parameter p inside swap only changes the local reference copy on swap's stack frame.", []),
            ("concept", "intermediate", "Which JVM error occurs when infinite recursion exhausts call frames?", None, "StackOverflowError||KEYWORDS:stackoverflowerror", "Infinite recursion fills the call stack and throws StackOverflowError.", []),
        ],
    },
    {
        "number": 12,
        "module_number": 2,
        "unit_title": "Unit 2.1: Class & Object Fundamentals",
        "slug": "constructors-default-parameterized-copy",
        "title": "Constructors: Default, Parameterized, and Copy Patterns",
        "estimated_minutes": 16,
        "story_text": "When you buy a new car from the factory, it doesn't roll off the line without wheels or an engine—assembly sets up every required part before handing you the keys. In Java, a constructor is that factory assembly step that guarantees an object starts in a valid state.",
        "intro_text": "A constructor is a special block invoked automatically when `new` creates an object. Java supports default (no-arg) constructors, parameterized constructors, and copy constructors for duplicating objects safely.",
        "explanation": _exp(
            "A constructor is an initializer with the exact same name as its class and no return type, invoked automatically at object creation time.",
            "To guarantee mandatory fields and invariants are initialized as soon as an object comes into existence.",
            "Without constructors, callers could forget to set required fields, leaving objects half-baked.",
            "If you write NO constructors, `javac` synthesizes a public no-arg default constructor. Once you define any parameterized constructor, the compiler stops generating the default one unless you write it explicitly.",
            ["Default / No-Arg Constructor", "Parameterized Constructor", "Copy Constructor `MyClass(MyClass other)`"],
            "class Student {\n    String name;\n    Student() { name = \"Guest\"; }\n    Student(String name) { this.name = name; }\n    Student(Student other) { this.name = other.name; }\n}",
            ["Constructors have NO return type—not even `void`.", "Constructor name MUST match the class name exactly.", "Copy constructors avoid reference-aliasing bugs by creating a new Heap instance."],
            ["Enforces valid initial state.", "Supports clean copying without `Cloneable` quirks."],
            ["Adding `void` accidentally turns a constructor into a regular method!"],
            ["Initializing immutable entities", "Defensive copying of objects", "Dependency injection"],
        ),
        "diagram_caption": "Default, Parameterized, and Copy constructor patterns for initializing objects.",
        "example_code": """public class Main {
    static class Course {
        String title;
        int credits;

        Course() {
            this.title = "Unassigned";
            this.credits = 3;
        }

        Course(String title, int credits) {
            this.title = title;
            this.credits = credits;
        }

        Course(Course other) {
            this.title = other.title;
            this.credits = other.credits;
        }

        void display() {
            System.out.println(title + " (" + credits + " credits)");
        }
    }

    public static void main(String[] args) {
        Course c1 = new Course();
        Course c2 = new Course("Java OOP", 4);
        Course c3 = new Course(c2);
        c3.title = "Java OOP - Honors";

        c1.display();
        c2.display();
        c3.display();
    }
}""",
        "example_explanation": [
            {"line": "Course()", "explanation": "No-arg constructor providing fallback defaults."},
            {"line": "Course(Course other)", "explanation": "Copy constructor creates an independent object so modifying c3 leaves c2 untouched."},
        ],
        "example_output": "Unassigned (3 credits)\nJava OOP (4 credits)\nJava OOP - Honors (4 credits)",
        "real_world_app": "Copy constructors are widely used in game state snapshots and immutable request builders.",
        "practice": {
            "beginner": "Add a parameterized constructor to a `Book` class taking `title` and `price`.",
            "intermediate": "Show what compiler error occurs when you define `Book(String t)` and then call `new Book()` without writing a no-arg constructor.",
            "advanced": "Implement a deep-copy constructor for a `Team` class containing a `List<String>` of members.",
        },
        "starter_code": """public class Main {
    static class User {
        String name;
        User(String name) { this.name = name; }
    }
    public static void main(String[] args) {
        User u = new User("Priya");
        System.out.println(u.name);
    }
}""",
        "questions": [
            ("mcq", "beginner", "What return type does a Java constructor declare?", None, None, "Constructors declare no return type at all, not even void.", [("void", False), ("int", False), ("No return type at all", True), ("Object", False)]),
            ("true_false", "beginner", "If you define a parameterized constructor in a class, Java still automatically generates a default no-arg constructor for you.", None, None, "Once you define ANY constructor, javac stops generating the implicit default constructor.", [("True", False), ("False", True)]),
            ("output_prediction", "intermediate", "What happens if you put `void` before a constructor: `void Car() {}`?", None, "KEYWORDS:method", "It becomes a normal method named Car(), not a constructor.", []),
            ("code_correction", "intermediate", "Fix the constructor header for class `Account`: `public void Account(double bal) { ... }`", None, "public Account(double bal)||KEYWORDS:public Account(", "Remove `void` so it is a constructor rather than a method.", []),
            ("concept", "advanced", "Why is a copy constructor often preferred over `b2 = b1` when duplicating mutable objects?", None, "KEYWORDS:independent||KEYWORDS:alias||KEYWORDS:copy", "A copy constructor allocates a separate Heap object so mutating the copy doesn't mutate the original.", []),
        ],
    },
    {
        "number": 13,
        "module_number": 2,
        "unit_title": "Unit 2.1: Class & Object Fundamentals",
        "slug": "constructor-overloading-and-chaining",
        "title": "Constructor Overloading and `this()` Constructor Chaining",
        "estimated_minutes": 15,
        "story_text": "At a coffee shop, you can order simply 'Coffee' (medium, regular milk), 'Coffee Large', or 'Coffee Large Oat Milk'. Behind the counter, all three orders flow into the same master barista recipe with defaults filled in—avoiding three separate coffee machines.",
        "intro_text": "Constructor overloading lets a class provide multiple convenient ways to instantiate objects, while `this(...)` constructor chaining routes simpler constructors to a primary master constructor so validation logic isn't duplicated.",
        "explanation": _exp(
            "Constructor overloading defines multiple constructors with different parameter lists in one class. Constructor chaining uses `this(args...)` to delegate initialization from one constructor to another.",
            "To offer flexible object construction while keeping validation in one canonical constructor.",
            "Copying the same validation `if` checks into 3 constructors causes bugs when rules change in one copy and not the others.",
            "A zero-arg or partial constructor calls `this(defaultValues...)` as its VERY FIRST statement, delegating to the full constructor.",
            ["Overloaded parameter signatures", "`this(...)` delegation call", "Primary/canonical constructor"],
            "class Box {\n    int w, h, d;\n    Box() { this(1, 1, 1); }\n    Box(int side) { this(side, side, side); }\n    Box(int w, int h, int d) { this.w = w; this.h = h; this.d = d; }\n}",
            ["`this(...)` MUST be the very first statement inside the constructor.", "A constructor cannot call both `this(...)` and `super(...)`.", "Avoid circular constructor calls (`A()` calling `A(1)` calling `A()`)."],
            ["Zero duplicated initialization or validation code.", "Convenient API ergonomics for callers."],
            ["Too many overloaded constructors with similar types can confuse callers (consider Builder pattern if >4–5 parameters)."],
            ["Configuration objects", "UI layout containers", "Java library classes like StringBuilder and File"],
        ),
        "diagram_caption": "Delegation chain from overloaded constructors to one canonical constructor via this().",
        "example_code": """public class Main {
    static class Rectangle {
        private int width;
        private int height;

        Rectangle() {
            this(1, 1);
        }

        Rectangle(int side) {
            this(side, side);
        }

        Rectangle(int width, int height) {
            if (width <= 0 || height <= 0) {
                throw new IllegalArgumentException("Dimensions must be positive");
            }
            this.width = width;
            this.height = height;
        }

        int area() { return width * height; }
    }

    public static void main(String[] args) {
        System.out.println("Default: " + new Rectangle().area());
        System.out.println("Square(5): " + new Rectangle(5).area());
        System.out.println("Rect(4,6): " + new Rectangle(4, 6).area());
    }
}""",
        "example_explanation": [
            {"line": "Rectangle() { this(1, 1); }", "explanation": "Delegates default construction to the 2-arg constructor."},
            {"line": "if (width <= 0 || height <= 0)", "explanation": "Validation lives in only ONE place, yet protects all three constructors."},
        ],
        "example_output": "Default: 1\nSquare(5): 25\nRect(4,6): 24",
        "real_world_app": "HTTP client configurations chain simple constructors into one master constructor that validates timeouts.",
        "practice": {
            "beginner": "Add a `Ticket` class with 3 overloaded constructors (no-arg, eventName, eventName+price).",
            "intermediate": "Trace the print order if each chained constructor prints a message after `this(...)`.",
            "advanced": "Explain why Java enforces `this(...)` to be the first statement in a constructor.",
        },
        "starter_code": """public class Main {
    static class Point {
        int x, y;
        Point() { this(0, 0); }
        Point(int x, int y) { this.x = x; this.y = y; }
    }
    public static void main(String[] args) {
        Point p = new Point();
        System.out.println(p.x + "," + p.y);
    }
}""",
        "questions": [
            ("mcq", "beginner", "Where must a `this(...)` constructor call appear inside another constructor?", None, None, "Java requires `this(...)` to be the very first statement.", [("Anywhere in the body", False), ("As the very first statement", True), ("As the last statement", False), ("Inside an if block", False)]),
            ("true_false", "beginner", "A constructor can call both `this(...)` and `super(...)` directly in the same constructor body.", None, None, "Both must be the first statement, so only one can appear in a given constructor.", [("True", False), ("False", True)]),
            ("output_prediction", "intermediate", "What is printed?", "public class Main {\n  static class A {\n    A() { this(5); System.out.print(\"1\"); }\n    A(int x) { System.out.print(x); }\n  }\n  public static void main(String[] args) { new A(); }\n}", "51", "A() invokes A(5) first (prints 5), then resumes and prints 1.", []),
            ("code_correction", "intermediate", "Fix the order error: `Box() { System.out.println(\"Init\"); this(1,1); }`", None, "this(1,1);||KEYWORDS:this(1,1)", "Move `this(1,1);` to the first line before `System.out.println`.", []),
            ("concept", "advanced", "Why is constructor chaining considered a best practice for validation?", None, "KEYWORDS:duplication||KEYWORDS:single", "It avoids duplicating validation rules across multiple constructors by centralizing them in one master constructor.", []),
        ],
    },
    {
        "number": 14,
        "module_number": 2,
        "unit_title": "Unit 2.2: Members, Lifecycles & Modifiers",
        "slug": "the-this-reference-keyword",
        "title": "The `this` Reference Keyword in Depth",
        "estimated_minutes": 14,
        "story_text": "If two people in a room are named Alex and someone asks 'What is Alex's ID?', it's ambiguous. Saying 'this Alex here' resolves it immediately. Inside a Java instance method, `this` points directly to the current object on the Heap.",
        "intro_text": "The `this` keyword is an implicit reference to the current object instance. It resolves parameter shadowing, enables fluent method chaining, and lets objects pass themselves to collaborating methods.",
        "explanation": _exp(
            "`this` is a final implicit reference inside instance methods and constructors pointing to the object on which the method or constructor was invoked.",
            "To disambiguate instance fields from local parameters, return the current object for fluent APIs, or pass self references.",
            "Writing `name = name;` inside a setter assigns the parameter to itself, leaving the Heap field unchanged!",
            "Whenever `obj.setAge(21)` runs, the JVM silently passes `obj` as the hidden `this` reference into the stack frame.",
            ["Field disambiguation (`this.field = field`)", "Constructor chaining (`this(...)`)", "Fluent builder chaining (`return this;`)", "Passing current instance (`registry.add(this)`)"],
            "class Builder {\n    private String query;\n    Builder select(String q) { this.query = q; return this; }\n}",
            ["`this` CANNOT be used inside a `static` method or `static` block.", "You cannot reassign `this = other;`.", "Fluent methods returning `this` enable chained calls like `b.a().b()`."],
            ["Cleaner parameter names matching field names.", "Enables expressive fluent builder APIs."],
            ["Forgetting `this.` during shadowing compiles silently and introduces logic bugs."],
            ["StringBuilder.append().append()", "Stream/Query builders", "Swing/Android event listener registration"],
        ),
        "diagram_caption": "Stack frame `this` reference pointing to the target object on the Heap to resolve parameter shadowing.",
        "example_code": """public class Main {
    static class QueryBuilder {
        private String table = "";
        private int limit = 10;

        public QueryBuilder from(String table) {
            this.table = table;
            return this;
        }

        public QueryBuilder limit(int limit) {
            this.limit = limit;
            return this;
        }

        public String build() {
            return "SELECT * FROM " + this.table + " LIMIT " + this.limit;
        }
    }

    public static void main(String[] args) {
        String sql = new QueryBuilder().from("students").limit(25).build();
        System.out.println(sql);
    }
}""",
        "example_explanation": [
            {"line": "this.table = table;", "explanation": "Disambiguates the Heap field `table` from the local parameter `table`."},
            {"line": "return this;", "explanation": "Returns the current QueryBuilder reference so `.limit(25)` can chain immediately."},
        ],
        "example_output": "SELECT * FROM students LIMIT 25",
        "real_world_app": "Java's `StringBuilder`, `HttpRequest.Builder`, and ORM query builders rely heavily on `return this;`.",
        "practice": {
            "beginner": "Observe what prints if you remove `this.` from `this.name = name;` in a constructor.",
            "intermediate": "Create a fluent `EmailBuilder` with `.to()`, `.subject()`, `.body()` returning `this`.",
            "advanced": "Explain why using `this` inside a `static` method causes a compile-time error.",
        },
        "starter_code": """public class Main {
    static class Person {
        String name;
        Person(String name) { this.name = name; }
    }
    public static void main(String[] args) {
        System.out.println(new Person("Ananya").name);
    }
}""",
        "questions": [
            ("mcq", "beginner", "What happens when you write `age = age;` inside `void setAge(int age)` without `this.`?", None, None, "The parameter shadows the field, assigning the parameter to itself while the field stays unchanged.", [("The field updates normally", False), ("The parameter assigns to itself and the field is unchanged", True), ("Compile error", False), ("Runtime exception", False)]),
            ("true_false", "beginner", "You can use `this.field` inside a `static` method.", None, None, "Static methods have no current object instance, so `this` does not exist.", [("True", False), ("False", True)]),
            ("output_prediction", "intermediate", "What is printed?", "public class Main {\n  int x = 5;\n  void setX(int x) { x = 20; }\n  public static void main(String[] a){ Main m = new Main(); m.setX(20); System.out.println(m.x); }\n}", "5", "Without `this.x`, `m.x` remains 5.", []),
            ("code_correction", "intermediate", "Fix `setX` so `m.x` becomes 20: `void setX(int x) { x = x; }`", None, "this.x = x;||KEYWORDS:this.x", "Use `this.x = x;` to assign the parameter to the instance field.", []),
            ("concept", "advanced", "What must a method return to support fluent chaining like `obj.step1().step2()`?", None, "this||KEYWORDS:this", "It returns `this` (the current object reference).", []),
        ],
    },
    {
        "number": 15,
        "module_number": 2,
        "unit_title": "Unit 2.2: Members, Lifecycles & Modifiers",
        "slug": "instance-vs-static-members",
        "title": "Instance Methods vs. `static` Methods and Variables",
        "estimated_minutes": 16,
        "story_text": "Every student in a college has their own Registration Number and GPA (instance fields), but there is only ONE College Name and ONE total-enrolled-students counter shared across the entire campus (static fields).",
        "intro_text": "The `static` keyword attaches a variable or method to the class itself rather than individual objects. Distinguishing class-level state from per-object state is essential for clean Java design.",
        "explanation": _exp(
            "Instance members belong to each separate object on the Heap. `static` members belong to the class template itself—only one copy exists in memory regardless of how many objects are created.",
            "To share constants, counters, and stateless utility functions across all instances.",
            "Storing a shared constant like `PI` inside every single `Circle` object wastes memory; making it `static` stores it once.",
            "Static members are loaded when the class loads and can be accessed via `ClassName.member` without creating an object. Static methods cannot access instance fields directly.",
            ["static variables (class-level shared state)", "static methods (no `this` pointer)", "Instance variables/methods (per-object)"],
            "class Student {\n    static int totalCount = 0;\n    String name;\n    Student(String name) { this.name = name; totalCount++; }\n    static int getTotalCount() { return totalCount; }\n}",
            ["Access static members via `ClassName.member`, not via an instance reference.", "Static methods CANNOT directly read instance variables or call instance methods.", "Instance methods CAN read static variables."],
            ["Memory efficiency for shared constants and counters.", "Convenient stateless utility methods like `Math.sqrt()`."],
            ["Mutable global static variables make unit tests interdependent and harder to parallelize."],
            ["`Math` utility methods", "Constants (`public static final`)", "Object counters / ID generators"],
        ),
        "diagram_caption": "Class-level static shared state vs per-object instance state.",
        "example_code": """public class Main {
    static class Ticket {
        private static int nextId = 1001;
        private final int ticketId;
        private final String holder;

        Ticket(String holder) {
            this.ticketId = nextId++;
            this.holder = holder;
        }

        static int getIssuedCount() {
            return nextId - 1001;
        }

        void print() {
            System.out.println("#" + ticketId + " - " + holder);
        }
    }

    public static void main(String[] args) {
        Ticket t1 = new Ticket("Aarav");
        Ticket t2 = new Ticket("Priya");
        t1.print();
        t2.print();
        System.out.println("Total issued: " + Ticket.getIssuedCount());
    }
}""",
        "example_explanation": [
            {"line": "private static int nextId = 1001;", "explanation": "Shared across all Ticket instances so each ticket gets a unique sequential ID."},
            {"line": "Ticket.getIssuedCount()", "explanation": "Invoked directly on the Ticket class without needing a specific object."},
        ],
        "example_output": "#1001 - Aarav\n#1002 - Priya\nTotal issued: 2",
        "real_world_app": "Standard Java APIs like `Math.max()`, `Collections.sort()`, and `Integer.parseInt()` are static utility methods.",
        "practice": {
            "beginner": "Write a `MathHelper` class with a `static double celsiusToFahrenheit(double c)` method.",
            "intermediate": "Observe the compile error when a `static` method tries to print an instance field `this.name`.",
            "advanced": "Explain why mutable `static` fields can cause subtle bugs in multi-user web servers.",
        },
        "starter_code": """public class Main {
    static int count = 0;
    Main() { count++; }
    public static void main(String[] args) {
        new Main(); new Main();
        System.out.println(Main.count);
    }
}""",
        "questions": [
            ("mcq", "beginner", "How many copies of a `static` variable exist if 1,000 objects of that class are instantiated?", None, None, "A static variable belongs to the class, so only 1 shared copy exists.", [("0", False), ("1", True), ("1000", False), ("Depends on RAM", False)]),
            ("true_false", "beginner", "A `static` method can directly access non-static instance variables without an object reference.", None, None, "Static methods have no `this` reference and cannot directly access instance members.", [("True", False), ("False", True)]),
            ("output_prediction", "intermediate", "What is printed?", "public class Main {\n  static int x = 1; int y = 1;\n  Main(){ x++; y++; }\n  public static void main(String[] a){ Main m1 = new Main(); Main m2 = new Main(); System.out.println(Main.x + \"-\" + m2.y); }\n}", "3-2", "Static x increments across both objects (1->2->3), while m2.y increments only once (1->2).", []),
            ("code_correction", "intermediate", "Why is calling `Math.sqrt(16)` valid without `new Math()`?", None, "KEYWORDS:static", "Because `sqrt` is a `static` method attached to the `Math` class.", []),
            ("concept", "advanced", "Why does `main()` have to be `static`?", None, "KEYWORDS:jvm||KEYWORDS:instance||KEYWORDS:object", "So the JVM can start execution before any object of the main class exists.", []),
        ],
    },
    {
        "number": 16,
        "module_number": 2,
        "unit_title": "Unit 2.2: Members, Lifecycles & Modifiers",
        "slug": "static-blocks-instance-initializers-order",
        "title": "`static` Blocks, Instance Initializer Blocks, and Initialization Order",
        "estimated_minutes": 15,
        "story_text": "When a theater opens for the season, the stage lights and sound system are calibrated ONCE before any audience arrives (static block). Then, before each individual show begins, props are reset on stage (instance initializer block) right before the actors step out (constructor).",
        "intro_text": "Beyond fields and constructors, Java supports static initializer blocks and instance initializer blocks. Knowing their exact execution order solves tricky interview and debugging questions.",
        "explanation": _exp(
            "Static blocks (`static { ... }`) run once when the class is first loaded into the JVM. Instance initializer blocks (`{ ... }`) run before the constructor body every time an object is created.",
            "To run complex multi-step setup for static resources or share common setup across multiple constructors.",
            "Sometimes initializing a static lookup map or loading native config requires loops or try/catch that don't fit on one line.",
            "Order for a single class: 1) Static variable initializers & static blocks (in source order, once). 2) Instance variable initializers & instance blocks (in source order, per `new`). 3) Constructor body.",
            ["Static variable initializers", "`static { ... }` block", "Instance `{ ... }` block", "Constructor body"],
            "class Demo {\n    static { System.out.println(\"1. Static\"); }\n    { System.out.println(\"2. Instance\"); }\n    Demo() { System.out.println(\"3. Constructor\"); }\n}",
            ["Static blocks run once per class loader, even before `main()` if in the main class.", "Instance blocks execute before every constructor.", "Avoid throwing unchecked exceptions inside static blocks (causes ExceptionInInitializerError)."],
            ["Cleanly initializes complex static collections.", "Shares pre-constructor setup across overloaded constructors."],
            ["Instance initializer blocks are rarely needed when `this(...)` constructor chaining suffices."],
            ["Pre-populating unmodifiable lookup maps", "Registering JDBC drivers or plugins"],
        ),
        "diagram_caption": "Exact 4-stage initialization timeline in Java from class load to constructor completion.",
        "example_code": """public class Main {
    static int configVersion;

    static {
        configVersion = 2;
        System.out.println("1. Static block ran (configVersion=" + configVersion + ")");
    }

    {
        System.out.println("2. Instance initializer block ran");
    }

    Main() {
        System.out.println("3. Constructor ran");
    }

    public static void main(String[] args) {
        System.out.println("--- Creating first object ---");
        new Main();
        System.out.println("--- Creating second object ---");
        new Main();
    }
}""",
        "example_explanation": [
            {"line": "static { ... }", "explanation": "Runs once when Main is loaded, before main() executes."},
            {"line": "{ ... }", "explanation": "Runs on each `new Main()`, immediately before Main() constructor body."},
        ],
        "example_output": "1. Static block ran (configVersion=2)\n--- Creating first object ---\n2. Instance initializer block ran\n3. Constructor ran\n--- Creating second object ---\n2. Instance initializer block ran\n3. Constructor ran",
        "real_world_app": "Frameworks use static initializers to populate immutable lookup tables once at startup.",
        "practice": {
            "beginner": "Predict how many times the static block runs if you create 5 objects.",
            "intermediate": "Write a static block that populates a `static Map<String, Integer>` of Java module credits.",
            "advanced": "Trace execution order when a class has two static blocks and two instance blocks.",
        },
        "starter_code": """public class Main {
    static { System.out.println("Static first"); }
    { System.out.println("Instance next"); }
    Main() { System.out.println("Constructor last"); }
    public static void main(String[] args) { new Main(); }
}""",
        "questions": [
            ("mcq", "beginner", "When does a `static` initializer block execute?", None, None, "It executes once when the class is loaded by the JVM.", [("Every time an object is created", False), ("Once when the class is loaded", True), ("After the constructor", False), ("Only when garbage collected", False)]),
            ("true_false", "beginner", "An instance initializer block runs BEFORE the constructor body on each object creation.", None, None, "Instance initializers execute right before the constructor body.", [("True", True), ("False", False)]),
            ("output_prediction", "intermediate", "What is printed?", "public class Main {\n  static { System.out.print(\"S\"); }\n  { System.out.print(\"I\"); }\n  Main(){ System.out.print(\"C\"); }\n  public static void main(String[] a){ new Main(); new Main(); }\n}", "SICIC", "S runs once on class load, then I followed by C runs for each of the two objects.", []),
            ("code_correction", "intermediate", "Fix the syntax to make this a static block: `static () { x = 5; }`", None, "static { x = 5; }||KEYWORDS:static {", "A static block has no parentheses: `static { ... }`.", []),
            ("concept", "advanced", "What error wraps an uncaught RuntimeException thrown inside a `static` block?", None, "ExceptionInInitializerError||KEYWORDS:exceptionininitializererror", "The JVM wraps failures during static initialization in ExceptionInInitializerError.", []),
        ],
    },
    {
        "number": 17,
        "module_number": 2,
        "unit_title": "Unit 2.2: Members, Lifecycles & Modifiers",
        "slug": "access-modifiers-and-packages",
        "title": "Access Modifiers (`public`, `private`, `protected`, package-private) & Packages",
        "estimated_minutes": 16,
        "story_text": "Think of a university campus: the main gate brochure is `public` for anyone; student study lounges are `package-private` for students inside that department building; faculty research labs are `protected` (accessible to the department and authorized visiting scholars/subclasses); and your personal locker is `private`—only you can open it.",
        "intro_text": "Packages organize classes into namespaces, while Java's four access levels control exactly which external classes can read or call each field, constructor, and method.",
        "explanation": _exp(
            "Packages group related classes into namespaces (`com.oopsverse.models`). Access modifiers (`public`, `protected`, default/package-private, `private`) enforce visibility boundaries.",
            "To prevent name collisions and enforce strict encapsulation boundaries across modules.",
            "If every field were `public`, any class in the project could bypass validation and corrupt invariants.",
            "`private` restricts access to the declaring class; package-private (no keyword) restricts to the same package; `protected` adds cross-package subclass access; `public` opens access everywhere.",
            ["public (everywhere)", "protected (same package + subclasses)", "default / package-private (same package)", "private (same class only)"],
            "package edu.oopsverse;\npublic class Vault {\n    private int pin;\n    protected String hint;\n    String note; // package-private\n}",
            ["Start as restrictive as possible (`private`), and widen only when needed.", "Top-level classes can only be `public` or package-private (never `private` or `protected`).", "Packages match directory paths on disk."],
            ["Prevents unintended coupling between packages.", "Allows changing private internals safely."],
            ["Forgetting a modifier defaults to package-private, which is broader than `private`."],
            ["Layered architectures (controller / service / repository)", "Library API design"],
        ),
        "diagram_caption": "Visibility scope matrix across all four Java access modifiers.",
        "example_code": """public class Main {
    static class Account {
        private double balance = 1000.0; // accessible only inside Account
        public String owner = "Rohan";   // accessible anywhere

        public void deposit(double amt) {
            if (amt > 0) balance += amt;
        }

        public double getBalance() {
            return balance;
        }
    }

    public static void main(String[] args) {
        Account acc = new Account();
        acc.deposit(500);
        System.out.println(acc.owner + ": " + acc.getBalance());
    }
}""",
        "example_explanation": [
            {"line": "private double balance = 1000.0;", "explanation": "Prevents external code from doing `acc.balance = -999`."},
            {"line": "public double getBalance()", "explanation": "Provides safe read-only access to the private field."},
        ],
        "example_output": "Rohan: 1500.0",
        "real_world_app": "Enterprise frameworks mark internal helper classes package-private so public APIs stay clean.",
        "practice": {
            "beginner": "List the four access levels in Java from most restrictive to least restrictive.",
            "intermediate": "Explain how `protected` differs from package-private when a subclass is in another package.",
            "advanced": "Why can't a top-level Java class be declared `private`?",
        },
        "starter_code": """public class Main {
    private int secret = 42;
    public int getSecret() { return secret; }
    public static void main(String[] args) {
        System.out.println(new Main().getSecret());
    }
}""",
        "questions": [
            ("mcq", "beginner", "Which access modifier restricts visibility strictly to the declaring class?", None, None, "`private` restricts access to inside the same class.", [("public", False), ("protected", False), ("private", True), ("default", False)]),
            ("true_false", "beginner", "If you omit an access modifier on a class member in Java, it becomes `public`.", None, None, "Omitting an access modifier makes it package-private (default), not public.", [("True", False), ("False", True)]),
            ("mcq", "intermediate", "Which two scopes can access a `protected` member?", None, None, "Same package AND subclasses (even in different packages).", [("Same class only", False), ("Same package and subclasses", True), ("Entire internet", False), ("Only static methods", False)]),
            ("concept", "intermediate", "What access levels are legal for a top-level (non-nested) class in Java?", None, "KEYWORDS:public,package", "Only `public` or package-private (no modifier).", []),
            ("code_correction", "advanced", "Best practice: change `public double salary;` in `Employee` so external code cannot assign negative values directly.", None, "private double salary;||KEYWORDS:private", "Make `salary` `private` and update it through a validated setter/method.", []),
        ],
    },
    {
        "number": 18,
        "module_number": 2,
        "unit_title": "Unit 2.2: Members, Lifecycles & Modifiers",
        "slug": "object-lifecycle-gc-final-fields",
        "title": "Object Lifecycle, Garbage Collection, and `final` Fields",
        "estimated_minutes": 15,
        "story_text": "In a self-cleaning library, as soon as every bookmark pointing to an unused scratchpad is thrown away, the cleaning crew recycles the paper automatically so shelves never overflow. Java's Garbage Collector works the same way—reclaiming unreachable Heap objects—while `final` fields act like permanent ink on an ID card.",
        "intro_text": "Java frees developers from manual `free()` calls through automatic Garbage Collection (GC), while `final` fields guarantee that critical references or values cannot be reassigned after initialization.",
        "explanation": _exp(
            "An object's lifecycle spans creation (`new`), active reachability, becoming unreachable, and reclamation by the JVM Garbage Collector. A `final` field can be assigned only once.",
            "To prevent memory leaks/dangling pointers and enforce constant/immutable fields.",
            "Manual memory deallocation in C/C++ easily causes use-after-free security bugs; GC eliminates that entire class of errors.",
            "GC traces live roots (stack variables, static refs) and sweeps unreachable Heap objects. Note: `System.gc()` is only a hint, never a guarantee. `final` instance fields must be initialized at declaration or in every constructor.",
            ["Reachable vs Unreachable object", "Garbage Collector (Mark & Sweep / G1GC)", "Blank `final` field", "try-with-resources (for OS handles/files)"],
            "class StudentId {\n    private final String regNo;\n    StudentId(String regNo) { this.regNo = regNo; }\n}",
            ["An object becomes eligible for GC when no live reference reaches it.", "A `final` reference cannot point to another object, though a mutable target object's internal state can still change.", "Never rely on `finalize()` (deprecated since Java 9); use `try-with-resources` for files/sockets."],
            ["Zero manual `free()` bugs.", "Clear immutability intent with `final`."],
            ["GC pauses can happen under heavy allocation.", "`final` alone on a `List` field doesn't prevent `.add()`!"],
            ["High-uptime web servers", "Immutable primary keys and IDs"],
        ),
        "diagram_caption": "Four stages of a Java object lifecycle from `new` to Garbage Collection.",
        "example_code": """import java.util.ArrayList;
import java.util.List;

public class Main {
    static class Passport {
        final String passportNumber;
        final List<String> stamps = new ArrayList<>();

        Passport(String passportNumber) {
            this.passportNumber = passportNumber;
        }
    }

    public static void main(String[] args) {
        Passport p = new Passport("IND-9081");
        p.stamps.add("Japan"); // Allowed: list reference is final, contents can mutate
        System.out.println(p.passportNumber + " stamps: " + p.stamps);

        p = null; // Previous Passport object is now unreachable & eligible for GC
        System.out.println("Object released for GC.");
    }
}""",
        "example_explanation": [
            {"line": "final String passportNumber;", "explanation": "Blank final field initialized once in the constructor and locked forever."},
            {"line": "p.stamps.add(\"Japan\");", "explanation": "Demonstrates that `final` locks the variable reference, not the mutability of ArrayList contents."},
            {"line": "p = null;", "explanation": "Drops the last reference so the Heap object becomes eligible for Garbage Collection."},
        ],
        "example_output": "IND-9081 stamps: [Japan]\nObject released for GC.",
        "real_world_app": "Entities assign `private final String id` in constructors so primary keys never accidentally change.",
        "practice": {
            "beginner": "Create a `final` constant `MAX_LOGIN_ATTEMPTS = 5` and try reassigning it to see the compiler error.",
            "intermediate": "Show three ways an object becomes eligible for GC (reassign ref, set null, method returns).",
            "advanced": "Explain why `try-with-resources` (`AutoCloseable`) is required for database connections even though Java has GC.",
        },
        "starter_code": """public class Main {
    final int id;
    Main(int id) { this.id = id; }
    public static void main(String[] args) {
        Main m = new Main(101);
        System.out.println(m.id);
    }
}""",
        "questions": [
            ("mcq", "beginner", "When does a Java object become eligible for Garbage Collection?", None, None, "When no live reference in the program can reach it.", [("Immediately after main starts", False), ("When no live reference points to it", True), ("When System.out.println prints it", False), ("Only when declared final", False)]),
            ("true_false", "beginner", "Calling `System.gc()` guarantees immediate destruction of all unused objects.", None, None, "`System.gc()` is only a suggestion to the JVM.", [("True", False), ("False", True)]),
            ("output_prediction", "intermediate", "Does `final List<String> items = new ArrayList<>(); items.add(\"A\");` compile?", None, "Yes||KEYWORDS:yes,compiles", "Yes! `final` prevents reassigning `items = ...`, not mutating the ArrayList itself.", []),
            ("code_correction", "intermediate", "A blank `final` field `final int code;` is uninitialized. Where MUST it be assigned if not at declaration?", None, "constructor||KEYWORDS:constructor", "Every constructor of the class must assign a blank `final` instance field.", []),
            ("concept", "advanced", "Why shouldn't developers rely on `finalize()` for closing files or DB connections?", None, "KEYWORDS:deprecated||KEYWORDS:unpredictable||KEYWORDS:try-with-resources", "Garbage collection timing is unpredictable and `finalize()` is deprecated; use `try-with-resources` instead.", []),
        ],
    },
    {
        "number": 19,
        "module_number": 3,
        "unit_title": "Unit 3.1: Inheritance Fundamentals",
        "slug": "introduction-to-inheritance-extends-is-a",
        "title": "Introduction to Inheritance (`extends`, IS-A Relationship)",
        "estimated_minutes": 15,
        "story_text": "Every smartphone is a mobile phone: it already knows how to place calls and send texts, and then adds cameras, GPS, and apps on top. Instead of reinventing calling logic for every new device, an `extends` hierarchy lets specialized classes inherit shared capabilities from a parent class.",
        "intro_text": "Inheritance is the second pillar of OOP. Using the `extends` keyword, a subclass (child) acquires the non-private fields and methods of a superclass (parent), establishing a true IS-A relationship.",
        "explanation": _exp(
            "Inheritance allows a new class (subclass) to derive from an existing class (superclass) using `extends`, inheriting accessible members and adding or specializing behavior.",
            "To reuse common code across related types and enable runtime polymorphism.",
            "Duplicating identical `name`, `email`, and `login()` code across Student, Faculty, and Admin classes creates maintenance nightmares.",
            "The subclass inherits `public` and `protected` members (and package-private if in the same package), while `private` members remain hidden in the parent and constructors are NOT inherited.",
            ["Superclass (Base / Parent)", "Subclass (Derived / Child)", "`extends` keyword", "IS-A test"],
            "class Vehicle { void start() { ... } }\nclass ElectricCar extends Vehicle { void charge() { ... } }",
            ["Only use inheritance when 'Child IS-A Parent' genuinely makes sense.", "Constructors are NOT inherited (though called via `super()`).", "Every class extends `Object` implicitly if no `extends` is written."],
            ["Eliminates duplicated shared code.", "Enables polymorphic handling via parent references."],
            ["Tightly couples subclass to parent implementation changes."],
            ["UI Component hierarchies", "Exception hierarchies (`RuntimeException extends Exception`)", "Domain user/vehicle hierarchies"],
        ),
        "diagram_caption": "UML inheritance diagram showing ElectricCar extending Vehicle (IS-A relationship).",
        "example_code": """public class Main {
    static class Vehicle {
        protected String brand;
        Vehicle(String brand) { this.brand = brand; }
        void startEngine() {
            System.out.println(brand + ": Engine started.");
        }
    }

    static class ElectricCar extends Vehicle {
        private int batteryKwh;
        ElectricCar(String brand, int batteryKwh) {
            super(brand);
            this.batteryKwh = batteryKwh;
        }
        void charge() {
            System.out.println(brand + " charging " + batteryKwh + " kWh battery.");
        }
    }

    public static void main(String[] args) {
        ElectricCar ev = new ElectricCar("Tesla", 75);
        ev.startEngine(); // inherited
        ev.charge();      // specialized
    }
}""",
        "example_explanation": [
            {"line": "class ElectricCar extends Vehicle", "explanation": "Establishes ElectricCar IS-A Vehicle and inherits startEngine()."},
            {"line": "ev.startEngine();", "explanation": "Calls the method inherited from Vehicle directly on the ElectricCar object."},
        ],
        "example_output": "Tesla: Engine started.\nTesla charging 75 kWh battery.",
        "real_world_app": "Java's `ArrayIndexOutOfBoundsException` inherits from `IndexOutOfBoundsException`, which inherits from `RuntimeException`.",
        "practice": {
            "beginner": "Create `Employee` with `name` and `salary`, and `Developer extends Employee` adding `language`.",
            "intermediate": "Test which fails the IS-A test: `Square extends Rectangle` vs `Stack extends ArrayList`.",
            "advanced": "Explain why `private` fields of a superclass exist inside the child object in memory even though the child cannot access them directly.",
        },
        "starter_code": """public class Main {
    static class Animal { void eat() { System.out.println("Eating..."); } }
    static class Dog extends Animal { void bark() { System.out.println("Bark!"); } }
    public static void main(String[] args) {
        Dog d = new Dog();
        d.eat(); d.bark();
    }
}""",
        "questions": [
            ("mcq", "beginner", "Which keyword creates an inheritance relationship between two classes in Java?", None, None, "Classes inherit from other classes using `extends`.", [("implements", False), ("extends", True), ("inherits", False), ("super", False)]),
            ("true_false", "beginner", "A subclass directly inherits the `private` fields and constructors of its superclass.", None, None, "Private fields and constructors are NOT directly inherited by subclasses.", [("True", False), ("False", True)]),
            ("output_prediction", "intermediate", "What is printed?", "public class Main {\n  static class P { protected int v = 10; }\n  static class C extends P { void show(){ System.out.println(v * 2); } }\n  public static void main(String[] a){ new C().show(); }\n}", "20", "C inherits protected field v=10 and prints 20.", []),
            ("concept", "intermediate", "What conceptual test determines whether Class B should extend Class A?", None, "IS-A||KEYWORDS:is-a", "The IS-A test (B IS-A A).", []),
            ("code_correction", "advanced", "Why is `class Car extends Engine` bad OOP design?", None, "KEYWORDS:has-a||KEYWORDS:composition", "A Car HAS-A Engine (composition), not IS-A Engine (inheritance).", []),
        ],
    },
    {
        "number": 20,
        "module_number": 3,
        "unit_title": "Unit 3.1: Inheritance Fundamentals",
        "slug": "types-of-inheritance-in-java",
        "title": "Types of Inheritance in Java (Single, Multilevel, Hierarchical)",
        "estimated_minutes": 15,
        "story_text": "Think of a family tree of living creatures: Animal sits at the top. Dog and Cat both branch off Animal (Hierarchical). Beneath Dog, Puppy extends Dog, forming a three-generation chain (Multilevel). Each link in that tree is a Single inheritance step.",
        "intro_text": "Java supports Single, Multilevel, and Hierarchical class inheritance directly via `extends` (while multiple/hybrid inheritance of types is achieved through interfaces).",
        "explanation": _exp(
            "Single inheritance involves one parent and one child; Multilevel forms a chain A -> B -> C; Hierarchical allows multiple children to share one common parent.",
            "To organize taxonomies cleanly at the right level of specialization.",
            "Knowing the supported patterns prevents invalid syntax like `class C extends A, B`.",
            "Every class in Java may list at most ONE class after `extends`, but can serve as parent to many subclasses or extend a class that itself extends another.",
            ["Single: A -> B", "Multilevel: A -> B -> C", "Hierarchical: A -> B and A -> C"],
            "class Animal {}\nclass Dog extends Animal {}      // Single\nclass Puppy extends Dog {}       // Multilevel\nclass Cat extends Animal {}      // Hierarchical",
            ["Java classes support at most one direct superclass.", "Keep multilevel chains shallow (usually <= 3–4 levels).", "Cyclic inheritance (`A extends B` and `B extends A`) is a compile error."],
            ["Cleanly models natural taxonomies.", "Avoids duplicating common sibling code."],
            ["Deep multilevel hierarchies become hard to trace and fragile."],
            ["Java Collection/Exception hierarchies", "Academic Person -> Student/Faculty hierarchies"],
        ),
        "diagram_caption": "Animal base class demonstrating Single, Multilevel (Puppy), and Hierarchical (Cat) inheritance.",
        "example_code": """public class Main {
    static class Animal {
        void eat() { System.out.println("Eating food"); }
    }
    static class Dog extends Animal {
        void bark() { System.out.println("Barking"); }
    }
    static class Puppy extends Dog {
        void play() { System.out.println("Puppy playing"); }
    }
    static class Cat extends Animal {
        void meow() { System.out.println("Meowing"); }
    }

    public static void main(String[] args) {
        Puppy p = new Puppy();
        p.eat();  // from Animal (multilevel)
        p.bark(); // from Dog
        p.play(); // own

        Cat c = new Cat();
        c.eat();  // shared parent (hierarchical)
        c.meow();
    }
}""",
        "example_explanation": [
            {"line": "Puppy extends Dog", "explanation": "Multilevel inheritance: Puppy gets both Dog's bark() and Animal's eat()."},
            {"line": "Cat extends Animal", "explanation": "Hierarchical inheritance: Cat shares Animal alongside Dog without sharing Dog's bark()."},
        ],
        "example_output": "Eating food\nBarking\nPuppy playing\nEating food\nMeowing",
        "real_world_app": "In OOPsVerse, `StudentProfile` and `FacultyProfile` both link to common `User` properties—a classic hierarchical split.",
        "practice": {
            "beginner": "Draw a multilevel hierarchy for `Person -> Student -> GraduateStudent`.",
            "intermediate": "Create a hierarchical shape structure: `Shape -> Circle` and `Shape -> Rectangle`.",
            "advanced": "Explain why cyclic inheritance (`class A extends B`, `class B extends A`) is impossible.",
        },
        "starter_code": """public class Main {
    static class A { void f1() { System.out.println("A"); } }
    static class B extends A { void f2() { System.out.println("B"); } }
    static class C extends B { void f3() { System.out.println("C"); } }
    public static void main(String[] args) { C obj = new C(); obj.f1(); obj.f2(); obj.f3(); }
}""",
        "questions": [
            ("mcq", "beginner", "Which inheritance pattern is `class C extends B` where `class B extends A`?", None, None, "A chain A -> B -> C is Multilevel inheritance.", [("Multiple", False), ("Multilevel", True), ("Hierarchical", False), ("Hybrid", False)]),
            ("true_false", "beginner", "In Java, a single parent class can have multiple subclasses extending it (Hierarchical inheritance).", None, None, "Many subclasses can extend one superclass.", [("True", True), ("False", False)]),
            ("output_prediction", "intermediate", "Does `class Dog extends Animal, Pet` compile in Java?", None, "No||KEYWORDS:no,compile error", "No—Java forbids extending more than one class.", []),
            ("concept", "intermediate", "Name the three class-inheritance forms directly supported via `extends` in Java.", None, "KEYWORDS:single,multilevel,hierarchical", "Single, Multilevel, and Hierarchical inheritance.", []),
            ("code_correction", "advanced", "Why does `class A extends B {} class B extends A {}` fail to compile?", None, "KEYWORDS:cyclic", "Java forbids cyclic inheritance loops.", []),
        ],
    },
    {
        "number": 21,
        "module_number": 3,
        "unit_title": "Unit 3.1: Inheritance Fundamentals",
        "slug": "diamond-problem-and-multiple-inheritance",
        "title": "Why Java Avoids Multiple Class Inheritance (Diamond Problem)",
        "estimated_minutes": 15,
        "story_text": "Suppose a Printer class and a Scanner class both inherit from Device and each defines its own `powerOn()` sequence. If an `AllInOne` class tried to inherit from both classes at once, calling `allInOne.powerOn()` would leave the computer confused: should it run Printer's version, Scanner's version, or both? That ambiguity is the Diamond Problem.",
        "intro_text": "Unlike C++, Java prohibits extending multiple classes simultaneously. Instead, Java keeps class inheritance single and achieves multiple-capability design cleanly through interfaces.",
        "explanation": _exp(
            "The Diamond Problem occurs when class D inherits from B and C, both of which inherit from A and override A's method—making D's inherited method ambiguous.",
            "To keep Java's object model simple, unambiguous, and safe from conflicting parent state.",
            "Multiple class inheritance brings duplicate state copies and fragile constructor/method dispatch resolution.",
            "Java forbids `class D extends B, C`. Instead, D can `implements B, C` (interfaces). If two interfaces provide conflicting `default` methods, the compiler forces D to explicitly override and resolve them.",
            ["Diamond shape (A -> B, C -> D)", "State & method ambiguity", "Interface solution (`implements I1, I2`)", "`InterfaceName.super.method()` disambiguation"],
            "interface Printer { default void init() { System.out.println(\"Printer\"); } }\ninterface Scanner { default void init() { System.out.println(\"Scanner\"); } }\nclass AllInOne implements Printer, Scanner {\n    public void init() { Printer.super.init(); Scanner.super.init(); }\n}",
            ["A class can extend ONLY ONE class, but implement MANY interfaces.", "Conflicting default interface methods MUST be overridden explicitly in the implementing class."],
            ["Zero silent ambiguity.", "Clean separation of state inheritance vs capability contracts."],
            ["Cannot inherit shared mutable fields from two unrelated parent classes (use composition instead)."],
            ["Multi-capability devices", "Java Collections (`ArrayList implements List, RandomAccess, Cloneable`)"],
        ),
        "diagram_caption": "The Diamond Problem showing why Java forbids extending two concrete subclasses of Device.",
        "example_code": """public class Main {
    interface Printer {
        default void start() { System.out.println("Printer ready"); }
    }
    interface Scanner {
        default void start() { System.out.println("Scanner ready"); }
    }

    static class AllInOne implements Printer, Scanner {
        @Override
        public void start() {
            Printer.super.start();
            Scanner.super.start();
        }
    }

    public static void main(String[] args) {
        new AllInOne().start();
    }
}""",
        "example_explanation": [
            {"line": "implements Printer, Scanner", "explanation": "Safely combines two capabilities without multiple class inheritance."},
            {"line": "Printer.super.start();", "explanation": "Explicitly resolves the diamond conflict between two default methods."},
        ],
        "example_output": "Printer ready\nScanner ready",
        "real_world_app": "Java classes regularly implement multiple interfaces (`Comparable`, `Serializable`, `AutoCloseable`) without ambiguity.",
        "practice": {
            "beginner": "Explain the Diamond Problem in 2–3 sentences using an example.",
            "intermediate": "Remove the `start()` override from `AllInOne` in the compiler to see Java's conflict error message.",
            "advanced": "Compare how Java handles multiple interface defaults vs how C++ uses virtual inheritance.",
        },
        "starter_code": """public class Main {
    interface A { default void hi() { System.out.println("A"); } }
    interface B { default void hi() { System.out.println("B"); } }
    static class C implements A, B {
        public void hi() { A.super.hi(); B.super.hi(); }
    }
    public static void main(String[] args) { new C().hi(); }
}""",
        "questions": [
            ("mcq", "beginner", "Why does Java disallow `class Child extends Parent1, Parent2`?", None, None, "To avoid ambiguity like the Diamond Problem and conflicting state.", [("To make files shorter", False), ("To prevent Diamond Problem ambiguity", True), ("Because interfaces don't exist", False), ("To disable constructors", False)]),
            ("true_false", "beginner", "A Java class can implement multiple interfaces at the same time.", None, None, "Java supports multiple interface implementation (`implements A, B`).", [("True", True), ("False", False)]),
            ("mcq", "intermediate", "What happens if class C implements two interfaces that both define the exact same `default void run()` method, and C does not override `run()`?", None, None, "Java produces a compile-time error forcing C to override `run()` explicitly.", [("It picks the first interface", False), ("Compile-time error", True), ("It runs both automatically", False), ("Runtime crash", False)]),
            ("code_correction", "intermediate", "How does class C explicitly call interface A's default `run()` inside C's override?", None, "A.super.run();||KEYWORDS:A.super.run", "Use `InterfaceName.super.methodName()`.", []),
            ("concept", "advanced", "How do Java developers combine stateful behavior from two classes without multiple inheritance?", None, "composition||KEYWORDS:composition", "By using composition (holding references to helper objects).", []),
        ],
    },
]
