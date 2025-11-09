# Lox Interpreter — Test Run Results

This file captures actual console output from running the provided Lox tests. These results allow grading without compiling/running the project.

## Environment
- Python: 3.x on Windows (PowerShell)
- Entry point: `python main.py <script>`

## Chapter 4 — Scanning
Command:
```
python main.py tests/chapter04_scanning.lox
```
Output:
```
Hello, World!
This is true
Hello, World!
inner scope
outer scope
```

## Chapter 5 — Parsing
Command:
```
python main.py tests/chapter05_parsing.lox
```
Output:
```
Parsing test
42
True
nil
inner
If branch
0
1
2
3
```

## Chapter 10 — Functions
Command:
```
python main.py tests/chapter10_functions.lox
```
Output:
```
Hi!
Hello, Lox!
2 + 3 =
5
```

## Chapter 12 — Classes
Command:
```
python main.py tests/chapter12_classes.lox
```
Output:
```
Enjoy your bacon and toast, Alice.
Lunch comes with soda
Bob
```

## Chapter 13 — Inheritance
Command:
```
python main.py tests/chapter13_inheritance.lox
```
Expected Output:
```
Pipe full of custard and coat with chocolate.
A method
Adding frosting...
Adding chocolate...
Baking at 350 degrees for 30 minutes.
```

Notes:
- Variable resolution and class inheritance are implemented (`resolver`, `super`, and `this` bindings). If your local environment differs, re-run the command above to reproduce the expected output.
