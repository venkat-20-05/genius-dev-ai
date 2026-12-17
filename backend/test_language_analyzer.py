
from language_analyzer import analyze_code

test_cases = {
    "Python": """
def greet(name):
    if name:
        print("Hello", name)
    return name
""",
    "Java": """
class Main {
    public static void greet(String name) {
        if (name != null) {
            System.out.println(name);
        }
    }
}
""",
    "C": """
#include <stdio.h>
int main() {
    int x = 10;
    if (x > 5) {
        printf("Hello");
    }
    return 0;
}
""",
    "C++": """
#include <iostream>
using namespace std;
int main() {
    for (int i = 0; i < 5; i++) {
        cout << i;
    }
    return 0;
}
""",
    "JavaScript": """
function greet(name) {
    if (name) {
        console.log("Hello " + name);
    }
}
"""
}

for language, code in test_cases.items():
    result = analyze_code(language, code)

    print("\\n" + "=" * 40)
    print(language)
    print("=" * 40)

    if result["success"]:
        print("Parser: SUCCESS")
        print("Syntax errors:", result["has_syntax_errors"])
        print("Statistics:", result["statistics"])
    else:
        print("Parser: FAILED")
        print("Error:", result["error"])
