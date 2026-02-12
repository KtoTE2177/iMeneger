from tkinter import *
from tkinter import messagebox, ttk
import os
import json
import re
import shutil
from datetime import datetime
import sys
import subprocess

# ============================================================================
# КОНФИГУРАЦИЯ ПОДДЕРЖИВАЕМЫХ ЯЗЫКОВ (20 языков)
# ============================================================================

LANGUAGES = {
    # Существующие языки
    'py': {
        'name': 'Python (.py)',
        'lang_id': 'python',
        'template': 'print("Hello, World!")',
        'template_new': '# Новый Python файл'
    },
    'html': {
        'name': 'HTML (.html)',
        'lang_id': 'html',
        'template': '<!DOCTYPE html>\n<html>\n<head>\n    <title>New Project</title>\n</head>\n<body>\n    <h1>Hello, World!</h1>\n</body>\n</html>',
        'template_new': '<!DOCTYPE html>\n<html>\n<head>\n    <title>New File</title>\n</head>\n<body>\n    \n</body>\n</html>'
    },
    'css': {
        'name': 'CSS (.css)',
        'lang_id': 'css',
        'template': 'body {\n    margin: 0;\n    padding: 0;\n    font-family: Arial, sans-serif;\n}',
        'template_new': '/* Новый CSS файл */'
    },
    'js': {
        'name': 'JavaScript (.js)',
        'lang_id': 'js',
        'template': 'console.log("Hello, World!");',
        'template_new': '// Новый JavaScript файл'
    },
    'txt': {
        'name': 'Text (.txt)',
        'lang_id': 'text',
        'template': 'Hello, World!',
        'template_new': ''
    },
    'json': {
        'name': 'JSON (.json)',
        'lang_id': 'json',
        'template': '{\n    "name": "project",\n    "version": "1.0"\n}',
        'template_new': '{\n    \n}'
    },
    'c': {
        'name': 'C (.c)',
        'lang_id': 'c',
        'template': '#include <stdio.h>\n\nint main() {\n    printf("Hello, World!\\n");\n    return 0;\n}',
        'template_new': '#include <stdio.h>\n\nint main() {\n    printf("Hello, World!\\n");\n    return 0;\n}'
    },
    'cpp': {
        'name': 'C++ (.cpp)',
        'lang_id': 'cpp',
        'template': '#include <iostream>\nusing namespace std;\n\nint main() {\n    cout << "Hello, World!" << endl;\n    return 0;\n}',
        'template_new': '#include <iostream>\nusing namespace std;\n\nint main() {\n    cout << "Hello, World!" << endl;\n    return 0;\n}'
    },
    'lua': {
        'name': 'Lua (.lua)',
        'lang_id': 'lua',
        'template': 'print("Hello, World!")',
        'template_new': '-- Новый Lua файл\nprint("Hello!")'
    },
    'java': {
        'name': 'Java (.java)',
        'lang_id': 'java',
        'template': 'public class Main {\n    public static void main(String[] args) {\n        System.out.println("Hello, World!");\n    }\n}',
        'template_new': 'public class NewClass {\n    public static void main(String[] args) {\n        System.out.println("Hello, World!");\n    }\n}'
    },
    'cs': {
        'name': 'C# (.cs)',
        'lang_id': 'csharp',
        'template': 'using System;\n\nclass Program\n{\n    static void Main()\n    {\n        Console.WriteLine("Hello, World!");\n    }\n}',
        'template_new': 'using System;\n\nclass Program\n{\n    static void Main()\n    {\n        Console.WriteLine("Hello, World!");\n    }\n}'
    },
    'rs': {
        'name': 'Rust (.rs)',
        'lang_id': 'rust',
        'template': 'fn main() {\n    println!("Hello, World!");\n}',
        'template_new': 'fn main() {\n    println!("Hello, World!");\n}'
    },
    'php': {
        'name': 'PHP (.php)',
        'lang_id': 'php',
        'template': '<?php\necho "Hello, World!";\n?>',
        'template_new': '<?php\necho "Hello, World!";\n?>'
    },
    'sql': {
        'name': 'SQL (.sql)',
        'lang_id': 'sql',
        'template': '-- SQL file\nSELECT * FROM users;',
        'template_new': '-- SQL скрипт\nSELECT * FROM table;'
    },
    # НОВЫЕ ЯЗЫКИ
    'ts': {
        'name': 'TypeScript (.ts)',
        'lang_id': 'typescript',
        'template': 'const greeting: string = "Hello, World!";\nconsole.log(greeting);',
        'template_new': '// Новый TypeScript файл\nconst message: string = "Hello!";\nconsole.log(message);'
    },
    'go': {
        'name': 'Go (.go)',
        'lang_id': 'go',
        'template': 'package main\n\nimport "fmt"\n\nfunc main() {\n    fmt.Println("Hello, World!")\n}',
        'template_new': 'package main\n\nfunc main() {\n    \n}'
    },
    'kt': {
        'name': 'Kotlin (.kt)',
        'lang_id': 'kotlin',
        'template': 'fun main() {\n    println("Hello, World!")\n}',
        'template_new': 'fun main() {\n    println("Hello!")\n}'
    },
    'rb': {
        'name': 'Ruby (.rb)',
        'lang_id': 'ruby',
        'template': 'puts "Hello, World!"',
        'template_new': '# Новый Ruby файл\nputs "Hello!"'
    },
    'sh': {
        'name': 'Shell/Bash (.sh)',
        'lang_id': 'bash',
        'template': '#!/bin/bash\necho "Hello, World!"',
        'template_new': '#!/bin/bash\necho "Hello!"'
    },
    'pl': {
        'name': 'Perl (.pl)',
        'lang_id': 'perl',
        'template': '#!/usr/bin/perl\nprint "Hello, World!\\n";',
        'template_new': '#!/usr/bin/perl\nprint "Hello!\\n";'
    }
}

# Порядок отображения языков в выпадающем списке (все 20 расширений)
LANGUAGE_ORDER = [
    'py', 'html', 'css', 'js', 'txt', 'json',
    'c', 'cpp', 'lua', 'java', 'cs', 'rs', 'php', 'sql',
    'ts', 'go', 'kt', 'rb', 'sh', 'pl'
]


# ============================================================================
# КЛАСС ПОДСВЕТКИ СИНТАКСИСА (20 языков)
# ============================================================================

class CodeHighlighter:
    def __init__(self, text_widget):
        self.text_widget = text_widget
        self.colors = {
            'keyword': '#f39c12',      # Оранжевый
            'builtin': '#9b59b6',      # Фиолетовый
            'string': '#27ae60',       # Зелёный
            'comment': '#7f8c8d',      # Серый
            'number': '#e74c3c',       # Красный
            'tag': '#3498db',          # Синий
            'attribute': '#2980b9',    # Тёмно-синий
            'property': '#8e44ad',     # Фиолетовый
            'selector': '#d35400',     # Тёмно-оранжевый
            'value': '#27ae60',        # Зелёный
            'important': '#c0392b',    # Тёмно-красный
            'doctype': '#95a5a6',      # Серый
            'key': '#3498db',          # Синий
            'preprocessor': '#e67e22', # Оранжево-красный
            'annotation': '#f1c40f',   # Жёлтый
            'operator': '#e67e22',     # Оранжевый
            'sql_keyword': '#3498db',  # Синий
            'function': '#00ffff',     # Голубой
            'variable': '#9b59b6',     # Фиолетовый
            'shebang': '#95a5a6',      # Серый для #! (bash/perl)
            'regex': '#27ae60'         # Зелёный для регулярных выражений
        }
        self.patterns = {
            # ---------- Существующие языки ----------
            'python': {
                'keywords': r'\b(and|as|assert|async|await|break|class|continue|def|del|elif|else|except|finally|for|from|global|if|import|in|is|lambda|nonlocal|not|or|pass|raise|return|try|while|with|yield|True|False|None)\b',
                'builtins': r'\b(print|len|str|int|float|list|dict|set|tuple|range|enumerate|zip|open|type|isinstance|super|__init__|self)\b',
                'strings': r'(\".*?\"|\'.*?\')',
                'comments': r'#.*$',
                'numbers': r'\b\d+\b'
            },
            'html': {
                'tags': r'</?\w+\b[^>]*>?',
                'attributes': r'\b(\w+)=',
                'comments': r'<!--.*?-->',
                'doctype': r'<!DOCTYPE.*?>'
            },
            'css': {
                'properties': r'\b(\w+-?\w+)\s*:',
                'selectors': r'([.#]?\w+)\s*{',
                'values': r':\s*([^;]+)',
                'comments': r'/\*.*?\*/',
                'important': r'!important'
            },
            'js': {
                'keywords': r'\b(var|let|const|function|return|if|else|for|while|do|switch|case|break|continue|class|extends|import|export|default|async|await|try|catch|finally|throw|new|this|typeof|instanceof|in|of|void|delete)\b',
                'builtins': r'\b(console|document|window|alert|prompt|confirm|parseInt|parseFloat|toString|JSON|Math|Date|Array|Object|String|Number|Boolean)\b',
                'strings': r'(\".*?\"|\'.*?\')',
                'comments': r'//.*$|/\*.*?\*/',
                'numbers': r'\b\d+\b'
            },
            'json': {
                'keys': r'\"(\w+)\"\s*:',
                'strings': r'\"[^\"]*\"',
                'numbers': r'\b\d+\b',
                'keywords': r'\b(true|false|null)\b'
            },
            'c': {
                'keywords': r'\b(auto|break|case|char|const|continue|default|do|double|else|enum|extern|float|for|goto|if|int|long|register|return|short|signed|sizeof|static|struct|switch|typedef|union|unsigned|void|volatile|while)\b',
                'preprocessor': r'#\s*(include|define|ifdef|ifndef|else|elif|endif|error|pragma|undef|line)\b',
                'strings': r'(\".*?\"|\'.*?\')',
                'comments': r'//.*$|/\*.*?\*/',
                'numbers': r'\b\d+\.?\d*\b'
            },
            'cpp': {
                'keywords': r'\b(alignas|alignof|and|and_eq|asm|auto|bitand|bitor|bool|break|case|catch|char|char8_t|char16_t|char32_t|class|compl|concept|const|consteval|constexpr|constinit|const_cast|continue|decltype|default|delete|do|double|dynamic_cast|else|enum|explicit|export|extern|false|float|for|friend|goto|if|inline|int|long|mutable|namespace|new|noexcept|nullptr|operator|or|or_eq|private|protected|public|register|reinterpret_cast|requires|return|short|signed|sizeof|static|static_assert|static_cast|struct|switch|template|this|thread_local|throw|true|try|typedef|typeid|typename|union|unsigned|using|virtual|void|volatile|while|xor|xor_eq)\b',
                'preprocessor': r'#\s*(include|define|ifdef|ifndef|else|elif|endif|error|pragma|undef|line)\b',
                'strings': r'(\".*?\"|\'.*?\')',
                'comments': r'//.*$|/\*.*?\*/',
                'numbers': r'\b\d+\.?\d*\b'
            },
            'lua': {
                'keywords': r'\b(and|break|do|else|elseif|end|false|for|function|if|in|local|nil|not|or|repeat|return|then|true|until|while)\b',
                'builtins': r'\b(print|type|tonumber|tostring|ipairs|pairs|table|string|math|os|io|coroutine|debug)\b',
                'strings': r'(\".*?\"|\'.*?\')',
                'comments': r'--.*$',
                'numbers': r'\b\d+\.?\d*\b',
                'function': r'\bfunction\s+(\w+)'
            },
            'java': {
                'keywords': r'\b(abstract|assert|boolean|break|byte|case|catch|char|class|const|continue|default|do|double|else|enum|extends|final|finally|float|for|goto|if|implements|import|instanceof|int|interface|long|native|new|null|package|private|protected|public|return|short|static|strictfp|super|switch|synchronized|this|throw|throws|transient|try|void|volatile|while|true|false)\b',
                'annotations': r'@\w+',
                'strings': r'(\".*?\"|\'.*?\')',
                'comments': r'//.*$|/\*.*?\*/',
                'numbers': r'\b\d+\.?\d*\b'
            },
            'csharp': {
                'keywords': r'\b(abstract|as|base|bool|break|byte|case|catch|char|checked|class|const|continue|decimal|default|delegate|do|double|else|enum|event|explicit|extern|false|finally|fixed|float|for|foreach|goto|if|implicit|in|int|interface|internal|is|lock|long|namespace|new|null|object|operator|out|override|params|private|protected|public|readonly|ref|return|sbyte|sealed|short|sizeof|stackalloc|static|string|struct|switch|this|throw|true|try|typeof|uint|ulong|unchecked|unsafe|ushort|using|virtual|void|volatile|while)\b',
                'preprocessor': r'#\s*(define|undef|if|elif|else|endif|line|error|warning|region|endregion|pragma)\b',
                'strings': r'(\".*?\"|\'.*?\')',
                'comments': r'//.*$|/\*.*?\*/',
                'numbers': r'\b\d+\.?\d*\b'
            },
            'rust': {
                'keywords': r'\b(as|break|const|continue|crate|else|enum|extern|false|fn|for|if|impl|in|let|loop|match|mod|move|mut|pub|ref|return|self|Self|static|struct|super|trait|true|type|unsafe|use|where|while|async|await|dyn)\b',
                'strings': r'(\".*?\"|\'.*?\')',
                'comments': r'//.*$|/\*.*?\*/',
                'numbers': r'\b\d+\.?\d*\b',
                'attributes': r'#!?\[.*?\]',
                'lifetime': r'\'\w+'
            },
            'php': {
                'keywords': r'\b(__halt_compiler|abstract|and|array|as|break|callable|case|catch|class|clone|const|continue|declare|default|die|do|echo|else|elseif|empty|enddeclare|endfor|endforeach|endif|endswitch|endwhile|eval|exit|extends|final|finally|for|foreach|function|global|goto|if|implements|include|include_once|instanceof|insteadof|interface|isset|list|namespace|new|or|print|private|protected|public|require|require_once|return|static|switch|throw|trait|try|unset|use|var|while|xor|yield|__CLASS__|__DIR__|__FILE__|__FUNCTION__|__LINE__|__METHOD__|__NAMESPACE__|__TRAIT__)\b',
                'preprocessor': r'<\?php|<\?|<\?=|\?>',
                'strings': r'(\".*?\"|\'.*?\')',
                'comments': r'//.*$|#.*$|/\*.*?\*/',
                'numbers': r'\b\d+\.?\d*\b'
            },
            'sql': {
                'keywords': r'\b(SELECT|INSERT|UPDATE|DELETE|FROM|WHERE|JOIN|INNER|LEFT|RIGHT|OUTER|ON|GROUP|BY|ORDER|HAVING|CREATE|TABLE|DROP|INDEX|ALTER|ADD|COLUMN|CONSTRAINT|PRIMARY|KEY|FOREIGN|REFERENCES|UNIQUE|DEFAULT|NOT|NULL|CHECK|IN|EXISTS|BETWEEN|LIKE|AND|OR|AS|DISTINCT|COUNT|SUM|AVG|MIN|MAX|INTO|VALUES|SET|TRUNCATE|UNION|ALL|INTERSECT|EXCEPT|WITH|VIEW|MATERIALIZED|FUNCTION|PROCEDURE|TRIGGER|CASE|WHEN|THEN|ELSE|END|CAST|CONVERT|COALESCE|NULLIF)\b',
                'strings': r'(\'.*?\'|".*?")',
                'comments': r'--.*$|/\*.*?\*/',
                'numbers': r'\b\d+\.?\d*\b',
                'operators': r'[=<>!]=?|<>|<=>|!=|>=|<=|\|\||&&|[-+*/%&|^]'
            },
            # ---------- НОВЫЕ ЯЗЫКИ ----------
            'typescript': {
                'keywords': r'\b(abstract|any|as|asserts|await|boolean|break|case|catch|class|const|continue|debugger|declare|default|do|else|enum|export|extends|false|finally|for|from|function|get|if|implements|import|in|infer|instanceof|interface|is|keyof|let|module|namespace|never|null|number|object|package|private|protected|public|readonly|require|return|set|static|string|super|switch|symbol|this|throw|true|try|type|typeof|undefined|unique|unknown|var|void|while|with|yield)\b',
                'builtins': r'\b(console|JSON|Math|Array|Object|String|Number|Boolean|RegExp|Date|Promise|Map|Set|WeakMap|WeakSet)\b',
                'strings': r'(\".*?\"|\'.*?\'|`.*?`)',
                'comments': r'//.*$|/\*.*?\*/',
                'numbers': r'\b\d+\.?\d*\b',
                'decorator': r'@\w+'
            },
            'go': {
                'keywords': r'\b(break|case|chan|const|continue|default|defer|else|fallthrough|for|func|go|goto|if|import|interface|map|package|range|return|select|struct|switch|type|var)\b',
                'builtins': r'\b(append|cap|close|complex|copy|delete|imag|len|make|new|panic|print|println|real|recover)\b',
                'strings': r'(\".*?\"|\'.*?\'|`.*?`)',
                'comments': r'//.*$|/\*.*?\*/',
                'numbers': r'\b\d+\.?\d*\b'
            },
            'kotlin': {
                'keywords': r'\b(abstract|actual|annotation|as|as?|break|by|catch|class|companion|const|constructor|continue|crossinline|data|delegate|do|dynamic|else|enum|expect|external|false|field|file|final|finally|for|fun|get|if|import|in|infix|init|inline|inner|interface|internal|is|it|lateinit|noinline|null|object|open|operator|out|override|package|private|protected|public|reified|return|sealed|set|super|suspend|tailrec|this|throw|true|try|typealias|typeof|val|var|vararg|when|while)\b',
                'annotations': r'@\w+',
                'strings': r'(\".*?\"|\'.*?\'|`.*?`|"""[\s\S]*?""")',
                'comments': r'//.*$|/\*.*?\*/',
                'numbers': r'\b\d+\.?\d*\b'
            },
            'ruby': {
                'keywords': r'\b(alias|and|begin|break|case|class|def|defined?|do|else|elsif|end|ensure|false|for|if|in|module|next|nil|not|or|redo|rescue|retry|return|self|super|then|true|undef|unless|until|when|while|yield|__ENCODING__|__END__|__FILE__|__LINE__)\b',
                'builtins': r'\b(puts|print|gets|chomp|require|include|extend|attr_reader|attr_writer|attr_accessor|raise|fail|catch|throw|lambda|proc|call|Array|Hash|String|Integer|Float|Regexp|Symbol|Time|File|Dir)\b',
                'strings': r'(\".*?\"|\'.*?\'|`.*?`|%r?\{.*?\}|%[qQrwxs]?\(.*?\)|%[qQrwxs]?<.*?>|%[qQrwxs]?\[.*?\])',
                'comments': r'#.*$',
                'numbers': r'\b\d+\.?\d*\b',
                'symbols': r':[a-zA-Z_][a-zA-Z0-9_]*\b',
                'regex': r'/([^/]|\\/)+/[imox]*'
            },
            'bash': {
                'shebang': r'^#!.*',
                'keywords': r'\b(if|then|else|elif|fi|case|esac|for|while|until|do|done|in|function|select|time|until|coproc|declare|typeset|local|readonly|export|unset|unsetopt|eval|exec|let|test|\[|\[\[|\]\]|exit|return|break|continue|shift|wait|printf|echo|source|\.)\b',
                'builtins': r'\b(cd|pwd|mkdir|rmdir|rm|cp|mv|cat|grep|sed|awk|find|xargs|chmod|chown|ps|kill|jobs|fg|bg|alias|unalias|history|type|command|builtin|enable)\b',
                'variables': r'\$[a-zA-Z_][a-zA-Z0-9_]*|\${\w+}|\$\d|\$[@*#?-$!]',
                'strings': r'(\".*?\"|\'.*?\')',
                'comments': r'#.*$',
                'numbers': r'\b\d+\b'
            },
            'perl': {
                'shebang': r'^#!.*perl',
                'keywords': r'\b(if|unless|else|elsif|for|foreach|while|until|do|continue|last|next|redo|goto|return|die|warn|exit|eval|sub|package|use|require|no|my|local|our|state|format|BEGIN|END|CHECK|INIT|UNITCHECK)\b',
                'builtins': r'\b(print|printf|say|open|close|read|write|sysopen|sysread|syswrite|seek|tell|truncate|fcntl|flock|chdir|chmod|chown|unlink|rename|mkdir|rmdir|glob|link|symlink|readlink|stat|lstat|utime|times|gmtime|localtime|time|sleep|alarm|caller|die|warn|exit|eval|reset|scalar|chomp|chop|chr|crypt|hex|index|lc|lcfirst|length|oct|ord|pack|reverse|rindex|sprintf|substr|uc|ucfirst|join|split|keys|values|each|pop|push|shift|unshift|splice|grep|map|sort|unpack|defined|undef|ref|bless|tie|untie|tied|dbmopen|dbmclose|select|getc|readline|tell|eof|fileno|binmode|accept|bind|connect|getpeername|getsockname|getsockopt|listen|recv|send|setsockopt|shutdown|socket|socketpair)\b',
                'strings': r'(\".*?\"|\'.*?\'|`.*?`|q/.*?/|qq/.*?/|qw/.*?/|qx/.*?/|qr/.*?/|m/.*?/|s/.*?/.*?/)',
                'comments': r'#.*$',
                'numbers': r'\b\d+\.?\d*\b',
                'variables': r'[\$%@][^\s\W]\w*(::\w+)*|[\$%@]\^?[A-Z]?|\$[\W_]',
                'regex': r'(?<=[^\\])\/.*?(?<!\\)\/[msixpogcdualn]*'
            }
        }
        self.setup_tags()

    def setup_tags(self):
        for tag_name, color in self.colors.items():
            self.text_widget.tag_configure(tag_name, foreground=color)

    def highlight(self, language, event=None):
        if language not in self.patterns:
            return

        for tag in self.colors.keys():
            self.text_widget.tag_remove(tag, "1.0", "end")

        content = self.text_widget.get("1.0", "end-1c")

        # Существующие языки
        if language == 'python':
            self.highlight_python(content)
        elif language == 'html':
            self.highlight_html(content)
        elif language == 'css':
            self.highlight_css(content)
        elif language == 'js':
            self.highlight_javascript(content)
        elif language == 'json':
            self.highlight_json(content)
        elif language == 'c':
            self.highlight_c(content)
        elif language == 'cpp':
            self.highlight_cpp(content)
        elif language == 'lua':
            self.highlight_lua(content)
        elif language == 'java':
            self.highlight_java(content)
        elif language == 'csharp':
            self.highlight_csharp(content)
        elif language == 'rust':
            self.highlight_rust(content)
        elif language == 'php':
            self.highlight_php(content)
        elif language == 'sql':
            self.highlight_sql(content)
        # Новые языки
        elif language == 'typescript':
            self.highlight_typescript(content)
        elif language == 'go':
            self.highlight_go(content)
        elif language == 'kotlin':
            self.highlight_kotlin(content)
        elif language == 'ruby':
            self.highlight_ruby(content)
        elif language == 'bash':
            self.highlight_bash(content)
        elif language == 'perl':
            self.highlight_perl(content)

    # ---------- Существующие методы подсветки ----------
    def highlight_python(self, content):
        patterns = self.patterns['python']
        for m in re.finditer(patterns['keywords'], content, re.MULTILINE):
            self.text_widget.tag_add("keyword", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['builtins'], content, re.MULTILINE):
            self.text_widget.tag_add("builtin", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['strings'], content, re.MULTILINE):
            self.text_widget.tag_add("string", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['comments'], content, re.MULTILINE):
            self.text_widget.tag_add("comment", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['numbers'], content, re.MULTILINE):
            self.text_widget.tag_add("number", f"1.0+{m.start()}c", f"1.0+{m.end()}c")

    def highlight_html(self, content):
        patterns = self.patterns['html']
        for m in re.finditer(patterns['tags'], content, re.MULTILINE):
            self.text_widget.tag_add("tag", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['attributes'], content, re.MULTILINE):
            self.text_widget.tag_add("attribute", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['comments'], content, re.MULTILINE | re.DOTALL):
            self.text_widget.tag_add("comment", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['doctype'], content, re.MULTILINE):
            self.text_widget.tag_add("doctype", f"1.0+{m.start()}c", f"1.0+{m.end()}c")

    def highlight_css(self, content):
        patterns = self.patterns['css']
        for m in re.finditer(patterns['properties'], content, re.MULTILINE):
            self.text_widget.tag_add("property", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['selectors'], content, re.MULTILINE):
            self.text_widget.tag_add("selector", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['values'], content, re.MULTILINE):
            self.text_widget.tag_add("value", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['comments'], content, re.MULTILINE | re.DOTALL):
            self.text_widget.tag_add("comment", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['important'], content, re.MULTILINE):
            self.text_widget.tag_add("important", f"1.0+{m.start()}c", f"1.0+{m.end()}c")

    def highlight_javascript(self, content):
        patterns = self.patterns['js']
        for m in re.finditer(patterns['keywords'], content, re.MULTILINE):
            self.text_widget.tag_add("keyword", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['builtins'], content, re.MULTILINE):
            self.text_widget.tag_add("builtin", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['strings'], content, re.MULTILINE):
            self.text_widget.tag_add("string", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(r'//.*$', content, re.MULTILINE):
            self.text_widget.tag_add("comment", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(r'/\*.*?\*/', content, re.MULTILINE | re.DOTALL):
            self.text_widget.tag_add("comment", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['numbers'], content, re.MULTILINE):
            self.text_widget.tag_add("number", f"1.0+{m.start()}c", f"1.0+{m.end()}c")

    def highlight_json(self, content):
        patterns = self.patterns['json']
        for m in re.finditer(patterns['keys'], content, re.MULTILINE):
            self.text_widget.tag_add("key", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['strings'], content, re.MULTILINE):
            self.text_widget.tag_add("string", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['numbers'], content, re.MULTILINE):
            self.text_widget.tag_add("number", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['keywords'], content, re.MULTILINE):
            self.text_widget.tag_add("keyword", f"1.0+{m.start()}c", f"1.0+{m.end()}c")

    def highlight_c(self, content):
        patterns = self.patterns['c']
        for m in re.finditer(patterns['keywords'], content, re.MULTILINE):
            self.text_widget.tag_add("keyword", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['preprocessor'], content, re.MULTILINE):
            self.text_widget.tag_add("preprocessor", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['strings'], content, re.MULTILINE):
            self.text_widget.tag_add("string", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['comments'], content, re.MULTILINE | re.DOTALL):
            self.text_widget.tag_add("comment", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['numbers'], content, re.MULTILINE):
            self.text_widget.tag_add("number", f"1.0+{m.start()}c", f"1.0+{m.end()}c")

    def highlight_cpp(self, content):
        patterns = self.patterns['cpp']
        for m in re.finditer(patterns['keywords'], content, re.MULTILINE):
            self.text_widget.tag_add("keyword", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['preprocessor'], content, re.MULTILINE):
            self.text_widget.tag_add("preprocessor", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['strings'], content, re.MULTILINE):
            self.text_widget.tag_add("string", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['comments'], content, re.MULTILINE | re.DOTALL):
            self.text_widget.tag_add("comment", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['numbers'], content, re.MULTILINE):
            self.text_widget.tag_add("number", f"1.0+{m.start()}c", f"1.0+{m.end()}c")

    def highlight_lua(self, content):
        patterns = self.patterns['lua']
        for m in re.finditer(patterns['keywords'], content, re.MULTILINE):
            self.text_widget.tag_add("keyword", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['builtins'], content, re.MULTILINE):
            self.text_widget.tag_add("builtin", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['strings'], content, re.MULTILINE):
            self.text_widget.tag_add("string", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['comments'], content, re.MULTILINE):
            self.text_widget.tag_add("comment", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['numbers'], content, re.MULTILINE):
            self.text_widget.tag_add("number", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['function'], content, re.MULTILINE):
            self.text_widget.tag_add("function", f"1.0+{m.start(1)}c", f"1.0+{m.end(1)}c")

    def highlight_java(self, content):
        patterns = self.patterns['java']
        for m in re.finditer(patterns['keywords'], content, re.MULTILINE):
            self.text_widget.tag_add("keyword", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['annotations'], content, re.MULTILINE):
            self.text_widget.tag_add("annotation", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['strings'], content, re.MULTILINE):
            self.text_widget.tag_add("string", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['comments'], content, re.MULTILINE | re.DOTALL):
            self.text_widget.tag_add("comment", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['numbers'], content, re.MULTILINE):
            self.text_widget.tag_add("number", f"1.0+{m.start()}c", f"1.0+{m.end()}c")

    def highlight_csharp(self, content):
        patterns = self.patterns['csharp']
        for m in re.finditer(patterns['keywords'], content, re.MULTILINE):
            self.text_widget.tag_add("keyword", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['preprocessor'], content, re.MULTILINE):
            self.text_widget.tag_add("preprocessor", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['strings'], content, re.MULTILINE):
            self.text_widget.tag_add("string", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['comments'], content, re.MULTILINE | re.DOTALL):
            self.text_widget.tag_add("comment", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['numbers'], content, re.MULTILINE):
            self.text_widget.tag_add("number", f"1.0+{m.start()}c", f"1.0+{m.end()}c")

    def highlight_rust(self, content):
        patterns = self.patterns['rust']
        for m in re.finditer(patterns['keywords'], content, re.MULTILINE):
            self.text_widget.tag_add("keyword", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['strings'], content, re.MULTILINE):
            self.text_widget.tag_add("string", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['comments'], content, re.MULTILINE | re.DOTALL):
            self.text_widget.tag_add("comment", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['numbers'], content, re.MULTILINE):
            self.text_widget.tag_add("number", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['attributes'], content, re.MULTILINE | re.DOTALL):
            self.text_widget.tag_add("preprocessor", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['lifetime'], content, re.MULTILINE):
            self.text_widget.tag_add("variable", f"1.0+{m.start()}c", f"1.0+{m.end()}c")

    def highlight_php(self, content):
        patterns = self.patterns['php']
        for m in re.finditer(patterns['keywords'], content, re.MULTILINE):
            self.text_widget.tag_add("keyword", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['preprocessor'], content, re.MULTILINE):
            self.text_widget.tag_add("preprocessor", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['strings'], content, re.MULTILINE):
            self.text_widget.tag_add("string", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['comments'], content, re.MULTILINE | re.DOTALL):
            self.text_widget.tag_add("comment", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['numbers'], content, re.MULTILINE):
            self.text_widget.tag_add("number", f"1.0+{m.start()}c", f"1.0+{m.end()}c")

    def highlight_sql(self, content):
        patterns = self.patterns['sql']
        for m in re.finditer(patterns['keywords'], content, re.IGNORECASE | re.MULTILINE):
            self.text_widget.tag_add("sql_keyword", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['strings'], content, re.MULTILINE):
            self.text_widget.tag_add("string", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['comments'], content, re.MULTILINE | re.DOTALL):
            self.text_widget.tag_add("comment", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['numbers'], content, re.MULTILINE):
            self.text_widget.tag_add("number", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['operators'], content, re.MULTILINE):
            self.text_widget.tag_add("operator", f"1.0+{m.start()}c", f"1.0+{m.end()}c")

    # ---------- НОВЫЕ МЕТОДЫ ПОДСВЕТКИ ----------
    def highlight_typescript(self, content):
        patterns = self.patterns['typescript']
        for m in re.finditer(patterns['keywords'], content, re.MULTILINE):
            self.text_widget.tag_add("keyword", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['builtins'], content, re.MULTILINE):
            self.text_widget.tag_add("builtin", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['strings'], content, re.MULTILINE):
            self.text_widget.tag_add("string", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['comments'], content, re.MULTILINE | re.DOTALL):
            self.text_widget.tag_add("comment", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['numbers'], content, re.MULTILINE):
            self.text_widget.tag_add("number", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['decorator'], content, re.MULTILINE):
            self.text_widget.tag_add("annotation", f"1.0+{m.start()}c", f"1.0+{m.end()}c")

    def highlight_go(self, content):
        patterns = self.patterns['go']
        for m in re.finditer(patterns['keywords'], content, re.MULTILINE):
            self.text_widget.tag_add("keyword", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['builtins'], content, re.MULTILINE):
            self.text_widget.tag_add("builtin", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['strings'], content, re.MULTILINE):
            self.text_widget.tag_add("string", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['comments'], content, re.MULTILINE | re.DOTALL):
            self.text_widget.tag_add("comment", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['numbers'], content, re.MULTILINE):
            self.text_widget.tag_add("number", f"1.0+{m.start()}c", f"1.0+{m.end()}c")

    def highlight_kotlin(self, content):
        patterns = self.patterns['kotlin']
        for m in re.finditer(patterns['keywords'], content, re.MULTILINE):
            self.text_widget.tag_add("keyword", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['annotations'], content, re.MULTILINE):
            self.text_widget.tag_add("annotation", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['strings'], content, re.MULTILINE):
            self.text_widget.tag_add("string", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['comments'], content, re.MULTILINE | re.DOTALL):
            self.text_widget.tag_add("comment", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['numbers'], content, re.MULTILINE):
            self.text_widget.tag_add("number", f"1.0+{m.start()}c", f"1.0+{m.end()}c")

    def highlight_ruby(self, content):
        patterns = self.patterns['ruby']
        for m in re.finditer(patterns['keywords'], content, re.MULTILINE):
            self.text_widget.tag_add("keyword", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['builtins'], content, re.MULTILINE):
            self.text_widget.tag_add("builtin", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['strings'], content, re.MULTILINE):
            self.text_widget.tag_add("string", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['comments'], content, re.MULTILINE):
            self.text_widget.tag_add("comment", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['numbers'], content, re.MULTILINE):
            self.text_widget.tag_add("number", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['symbols'], content, re.MULTILINE):
            self.text_widget.tag_add("variable", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['regex'], content, re.MULTILINE):
            self.text_widget.tag_add("regex", f"1.0+{m.start()}c", f"1.0+{m.end()}c")

    def highlight_bash(self, content):
        patterns = self.patterns['bash']
        for m in re.finditer(patterns['shebang'], content, re.MULTILINE):
            self.text_widget.tag_add("shebang", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['keywords'], content, re.MULTILINE):
            self.text_widget.tag_add("keyword", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['builtins'], content, re.MULTILINE):
            self.text_widget.tag_add("builtin", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['variables'], content, re.MULTILINE):
            self.text_widget.tag_add("variable", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['strings'], content, re.MULTILINE):
            self.text_widget.tag_add("string", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['comments'], content, re.MULTILINE):
            self.text_widget.tag_add("comment", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['numbers'], content, re.MULTILINE):
            self.text_widget.tag_add("number", f"1.0+{m.start()}c", f"1.0+{m.end()}c")

    def highlight_perl(self, content):
        patterns = self.patterns['perl']
        for m in re.finditer(patterns['shebang'], content, re.MULTILINE):
            self.text_widget.tag_add("shebang", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['keywords'], content, re.MULTILINE):
            self.text_widget.tag_add("keyword", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['builtins'], content, re.MULTILINE):
            self.text_widget.tag_add("builtin", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['strings'], content, re.MULTILINE):
            self.text_widget.tag_add("string", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['comments'], content, re.MULTILINE):
            self.text_widget.tag_add("comment", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['numbers'], content, re.MULTILINE):
            self.text_widget.tag_add("number", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['variables'], content, re.MULTILINE):
            self.text_widget.tag_add("variable", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(patterns['regex'], content, re.MULTILINE):
            self.text_widget.tag_add("regex", f"1.0+{m.start()}c", f"1.0+{m.end()}c")


# ============================================================================
# КЛАСС КНОПКИ СО СКРУГЛЕННЫМИ УГЛАМИ
# ============================================================================

class RoundedButton:
    def __init__(self, parent, text, command, bg='#3498db', fg='white', hover_bg='#2980b9', width=200, height=50):
        self.canvas = Canvas(parent, width=width, height=height,
                           highlightthickness=0, bg=parent['bg'])
        self.command = command
        self.bg = bg
        self.hover_bg = hover_bg
        self.fg = fg
        self.width = width
        self.height = height

        self.button_bg = self.create_rounded_rect(5, 5, width-5, height-5, radius=15, fill=bg)
        self.text = self.canvas.create_text(width//2, height//2, text=text,
                                          fill=fg, font=('Arial', 12, 'bold'))

        self.canvas.bind("<Button-1>", self.on_click)
        self.canvas.bind("<Enter>", self.on_enter)
        self.canvas.bind("<Leave>", self.on_leave)
        self.canvas.pack(pady=10)

    def create_rounded_rect(self, x1, y1, x2, y2, radius=25, **kwargs):
        points = [x1+radius, y1,
                 x1+radius, y1,
                 x2-radius, y1,
                 x2-radius, y1,
                 x2, y1,
                 x2, y1+radius,
                 x2, y1+radius,
                 x2, y2-radius,
                 x2, y2-radius,
                 x2, y2,
                 x2-radius, y2,
                 x2-radius, y2,
                 x1+radius, y2,
                 x1+radius, y2,
                 x1, y2,
                 x1, y2-radius,
                 x1, y2-radius,
                 x1, y1+radius,
                 x1, y1+radius,
                 x1, y1]
        return self.canvas.create_polygon(points, **kwargs, smooth=True)

    def on_click(self, event):
        self.command()

    def on_enter(self, event):
        self.canvas.itemconfig(self.button_bg, fill=self.hover_bg)

    def on_leave(self, event):
        self.canvas.itemconfig(self.button_bg, fill=self.bg)

    def enable(self):
        self.canvas.itemconfig(self.button_bg, fill=self.bg)
        self.canvas.bind("<Button-1>", self.on_click)

    def disable(self):
        self.canvas.itemconfig(self.button_bg, fill='#95a5a6')
        self.canvas.unbind("<Button-1>")


# ============================================================================
# КЛАСС СОЗДАНИЯ ПРОЕКТА (С ВЫПАДАЮЩИМ СПИСКОМ)
# ============================================================================

class ProjectCreator:
    def __init__(self, tk):
        self.tk = tk
        self.main_frame = Frame(tk, bg='#2c3e50')
        self.projects_dir = "projects"
        self.create_projects_dir()

    def create_projects_dir(self):
        if not os.path.exists(self.projects_dir):
            os.makedirs(self.projects_dir)

    def show(self):
        self.clear_window()
        self.main_frame = Frame(tk, bg='#2c3e50')
        self.main_frame.pack(fill='both', expand=True)

        title = Label(self.main_frame, text="Создание нового проекта",
                     bg='#2c3e50', fg='white', font=('Arial', 16, 'bold'))
        title.pack(pady=20)

        name_label = Label(self.main_frame, text="Название проекта:",
                          bg='#2c3e50', fg='white', font=('Arial', 10))
        name_label.pack(pady=(20, 5))

        self.name_entry = Entry(self.main_frame, font=('Arial', 12), width=30)
        self.name_entry.pack(pady=5)
        self.name_entry.bind('<KeyRelease>', self.check_fields)

        desc_label = Label(self.main_frame, text="Описание проекта:",
                          bg='#2c3e50', fg='white', font=('Arial', 10))
        desc_label.pack(pady=(20, 5))

        self.desc_text = Text(self.main_frame, font=('Arial', 12), width=30, height=4)
        self.desc_text.pack(pady=5)
        self.desc_text.bind('<KeyRelease>', self.check_fields)

        # --- ВЫПАДАЮЩИЙ СПИСОК ДЛЯ ВЫБОРА ЯЗЫКА ---
        ext_label = Label(self.main_frame, text="Расширение начального файла:",
                         bg='#2c3e50', fg='white', font=('Arial', 10))
        ext_label.pack(pady=(20, 5))

        # Переменная для хранения расширения (значение)
        self.ext_var = StringVar(value=LANGUAGE_ORDER[0])

        # Переменная для отображения в комбобоксе (название языка)
        display_var = StringVar(value=LANGUAGES[LANGUAGE_ORDER[0]]['name'])

        ext_frame = Frame(self.main_frame, bg='#2c3e50')
        ext_frame.pack(pady=5)

        # Создаём Combobox со списком названий языков
        lang_names = [LANGUAGES[ext]['name'] for ext in LANGUAGE_ORDER]
        self.ext_combo = ttk.Combobox(ext_frame, values=lang_names, state="readonly",
                                      textvariable=display_var, width=30)
        self.ext_combo.pack()

        # Привязываем событие выбора – обновляем self.ext_var (расширение)
        def on_lang_select(event):
            selected_name = self.ext_combo.get()
            for ext, lang in LANGUAGES.items():
                if lang['name'] == selected_name:
                    self.ext_var.set(ext)
                    break

        self.ext_combo.bind('<<ComboboxSelected>>', on_lang_select)
        # Принудительно вызовем обработчик, чтобы установить начальное расширение
        self.ext_combo.event_generate('<<ComboboxSelected>>')
        # --- КОНЕЦ ВЫПАДАЮЩЕГО СПИСКА ---

        button_frame = Frame(self.main_frame, bg='#2c3e50')
        button_frame.pack(pady=30)

        self.btn_create = RoundedButton(button_frame, "✅ Создать проект", self.create_project,
                                      bg='#27ae60', hover_bg='#219a52', width=180, height=45)
        self.btn_create.disable()

        self.btn_back = RoundedButton(button_frame, "⬅️ Назад", self.back_to_menu,
                                    bg='#e74c3c', hover_bg='#c0392b', width=180, height=45)

    def check_fields(self, event=None):
        name = self.name_entry.get().strip()
        description = self.desc_text.get("1.0", END).strip()
        if name and description:
            self.btn_create.enable()
        else:
            self.btn_create.disable()

    def create_project(self):
        name = self.name_entry.get().strip()
        description = self.desc_text.get("1.0", END).strip()
        extension = self.ext_var.get()  # здесь уже лежит расширение (py, html, ...)

        project_path = os.path.join(self.projects_dir, name)
        if os.path.exists(project_path):
            self.show_error_message(f"Проект '{name}' уже существует!")
            return

        try:
            os.makedirs(project_path)

            initial_file_content = LANGUAGES[extension]['template']

            project_data = {
                'name': name,
                'description': description,
                'created_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'version': '1.0',
                'files': {
                    f'main.{extension}': initial_file_content
                }
            }

            json_path = os.path.join(project_path, 'project.json')
            with open(json_path, 'w', encoding='utf-8') as f:
                json.dump(project_data, f, ensure_ascii=False, indent=4)

            cod_json_path = os.path.join(project_path, 'cod.json')
            with open(cod_json_path, 'w', encoding='utf-8') as f:
                json.dump(project_data['files'], f, ensure_ascii=False, indent=4)

            self.show_success_message(name)

        except Exception as e:
            self.show_error_message(f"Ошибка при создании проекта: {str(e)}")

    def show_success_message(self, project_name):
        for widget in self.main_frame.winfo_children():
            if isinstance(widget, Label) and widget['text'].startswith('✅'):
                widget.destroy()
        success_label = Label(self.main_frame,
                             text=f"✅ Проект '{project_name}' успешно создан!",
                             bg='#2c3e50', fg='#27ae60', font=('Arial', 12, 'bold'))
        success_label.pack(pady=10)
        self.tk.after(2000, self.back_to_menu)

    def show_error_message(self, message):
        for widget in self.main_frame.winfo_children():
            if isinstance(widget, Label) and widget['text'].startswith('❌'):
                widget.destroy()
        error_label = Label(self.main_frame, text=f"❌ {message}",
                           bg='#2c3e50', fg='#e74c3c', font=('Arial', 12, 'bold'))
        error_label.pack(pady=10)

    def back_to_menu(self):
        show_main_menu()

    def clear_window(self):
        for widget in self.tk.winfo_children():
            widget.destroy()


# ============================================================================
# КЛАСС РЕДАКТОРА ПРОЕКТА (С ВЫПАДАЮЩИМ СПИСКОМ ПРИ ДОБАВЛЕНИИ ФАЙЛА)
# ============================================================================

class ProjectEditor:
    def __init__(self, tk, project_name):
        self.tk = tk
        self.project_name = project_name
        self.project_path = os.path.join("projects", project_name)
        self.cod_json_path = os.path.join(self.project_path, "cod.json")
        self.current_file = None
        self.text_widgets = {}
        self.highlighter = None
        self.load_project_data()

    def load_project_data(self):
        try:
            with open(self.cod_json_path, 'r', encoding='utf-8') as f:
                self.files_data = json.load(f)
        except:
            self.files_data = {}

    def show(self):
        self.clear_window()

        self.tab_frame = Frame(tk, bg='#34495e')
        self.tab_frame.pack(fill='x', padx=10, pady=5)

        for filename in self.files_data.keys():
            tab_btn = Button(self.tab_frame, text=filename,
                           command=lambda f=filename: self.open_file(f),
                           bg='#34495e', fg='white', relief='flat',
                           font=('Arial', 10))
            tab_btn.pack(side=LEFT, padx=2)

        add_file_btn = Button(self.tab_frame, text="+",
                            command=self.add_new_file,
                            bg='#27ae60', fg='white', relief='flat',
                            font=('Arial', 12, 'bold'), width=3)
        add_file_btn.pack(side=LEFT, padx=5)

        self.editor_frame = Frame(tk, bg='#2c3e50')
        self.editor_frame.pack(fill='both', expand=True, padx=10, pady=5)

        toolbar = Frame(self.editor_frame, bg='#34495e')
        toolbar.pack(fill='x')

        self.save_btn = Button(toolbar, text="💾 Сохранить",
                             command=self.save_current_file,
                             bg='#3498db', fg='white', font=('Arial', 10))
        self.save_btn.pack(side=LEFT, padx=5, pady=2)

        self.import_btn = Button(toolbar, text="📤 Экспорт на рабочий стол",
                               command=self.export_project,
                               bg='#9b59b6', fg='white', font=('Arial', 10))
        self.import_btn.pack(side=LEFT, padx=5, pady=2)

        self.lang_label = Label(toolbar, text="", bg='#34495e', fg='white', font=('Arial', 10))
        self.lang_label.pack(side=RIGHT, padx=10, pady=2)

        self.text_area = Text(self.editor_frame, bg='#1e272e', fg='white',
                            insertbackground='white', font=('Consolas', 12),
                            selectbackground='#3498db')
        self.text_area.pack(fill='both', expand=True, padx=5, pady=5)

        self.highlighter = CodeHighlighter(self.text_area)
        self.text_area.bind('<KeyRelease>', self.on_text_change)

        self.bottom_frame = Frame(tk, bg='#2c3e50')
        self.bottom_frame.pack(fill='x', pady=10)

        if self.files_data:
            first_file = list(self.files_data.keys())[0]
            self.open_file(first_file)

        RoundedButton(self.bottom_frame, "⬅️ Назад",
                     lambda: show_project_details(self.project_name),
                     bg='#e74c3c', hover_bg='#c0392b', width=150, height=40)

    def export_project(self):
        self.save_current_file()
        try:
            desktop_path = os.path.join(os.path.expanduser("~"), "Desktop")
            export_folder = os.path.join(desktop_path, self.project_name)

            if os.path.exists(export_folder):
                result = messagebox.askyesno(
                    "Папка существует",
                    f"Папка '{self.project_name}' уже существует на рабочем столе. Перезаписать?"
                )
                if not result:
                    return
                shutil.rmtree(export_folder)

            os.makedirs(export_folder)

            for filename, content in self.files_data.items():
                file_path = os.path.join(export_folder, filename)
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(content)

            project_json_src = os.path.join(self.project_path, 'project.json')
            project_json_dst = os.path.join(export_folder, 'project_info.json')
            if os.path.exists(project_json_src):
                shutil.copy2(project_json_src, project_json_dst)

            messagebox.showinfo(
                "Успешный экспорт",
                f"Проект '{self.project_name}' успешно экспортирован на рабочий стол!\n\n"
                f"Путь: {export_folder}"
            )

            if os.name == 'nt':
                os.startfile(export_folder)
            elif os.name == 'posix':
                if sys.platform == "darwin":
                    subprocess.Popen(["open", export_folder])
                else:
                    subprocess.Popen(["xdg-open", export_folder])

        except Exception as e:
            messagebox.showerror(
                "Ошибка экспорта",
                f"Не удалось экспортировать проект: {str(e)}"
            )

    def get_language_from_extension(self, filename):
        ext = filename.split('.')[-1].lower()
        return LANGUAGES.get(ext, {}).get('lang_id', 'text')

    def on_text_change(self, event=None):
        if self.current_file:
            language = self.get_language_from_extension(self.current_file)
            self.highlighter.highlight(language)

    def open_file(self, filename):
        self.current_file = filename
        self.text_area.delete(1.0, END)
        self.text_area.insert(1.0, self.files_data[filename])

        language = self.get_language_from_extension(filename)
        self.lang_label.config(text=f"Язык: {language.upper()}")
        self.highlighter.highlight(language)

        for widget in self.tab_frame.winfo_children():
            if isinstance(widget, Button) and widget['text'] == filename:
                widget.configure(bg='#3498db')
            elif isinstance(widget, Button) and widget['text'] != '+':
                widget.configure(bg='#34495e')

    def add_new_file(self):
        def create_file():
            filename = filename_entry.get().strip()
            extension = ext_var.get()

            if not filename:
                messagebox.showerror("Ошибка", "Введите имя файла!")
                return

            if '.' not in filename:
                filename = f"{filename}.{extension}"

            if filename in self.files_data:
                messagebox.showerror("Ошибка", "Файл с таким именем уже существует!")
                return

            initial_content = LANGUAGES[extension]['template_new']

            self.files_data[filename] = initial_content
            self.save_all_files()
            add_window.destroy()
            self.show()

        add_window = Toplevel(tk)
        add_window.title("Новый файл")
        add_window.geometry("400x250")
        add_window.configure(bg='#2c3e50')
        add_window.resizable(False, False)

        name_frame = Frame(add_window, bg='#2c3e50')
        name_frame.pack(pady=10, padx=20, fill='x')
        Label(name_frame, text="Имя файла:", bg='#2c3e50', fg='white', font=('Arial', 10)).pack(anchor='w')
        filename_entry = Entry(name_frame, font=('Arial', 12), width=25)
        filename_entry.pack(pady=5, fill='x')

        # --- ВЫПАДАЮЩИЙ СПИСОК ДЛЯ ВЫБОРА РАСШИРЕНИЯ ---
        ext_frame = Frame(add_window, bg='#2c3e50')
        ext_frame.pack(pady=10, padx=20, fill='x')
        Label(ext_frame, text="Расширение файла:", bg='#2c3e50', fg='white', font=('Arial', 10)).pack(anchor='w')

        # Переменная для хранения расширения
        ext_var = StringVar(value=LANGUAGE_ORDER[0])
        # Переменная для отображения
        display_var = StringVar(value=LANGUAGES[LANGUAGE_ORDER[0]]['name'])

        # Список названий языков
        lang_names = [LANGUAGES[ext]['name'] for ext in LANGUAGE_ORDER]
        ext_combo = ttk.Combobox(ext_frame, values=lang_names, state="readonly",
                                 textvariable=display_var, width=30)
        ext_combo.pack(pady=5)

        def on_lang_select(event):
            selected_name = ext_combo.get()
            for ext, lang in LANGUAGES.items():
                if lang['name'] == selected_name:
                    ext_var.set(ext)
                    break

        ext_combo.bind('<<ComboboxSelected>>', on_lang_select)
        ext_combo.event_generate('<<ComboboxSelected>>')  # установить начальное расширение
        # --- КОНЕЦ ВЫПАДАЮЩЕГО СПИСКА ---

        Button(add_window, text="✅ Создать файл", command=create_file,
              bg='#27ae60', fg='white', font=('Arial', 11), height=2).pack(pady=15)

        filename_entry.focus()

    def save_current_file(self):
        if self.current_file:
            self.files_data[self.current_file] = self.text_area.get(1.0, END).rstrip('\n')
            self.save_all_files()
            messagebox.showinfo("Сохранено", f"Файл '{self.current_file}' сохранен!")

    def save_all_files(self):
        try:
            with open(self.cod_json_path, 'w', encoding='utf-8') as f:
                json.dump(self.files_data, f, ensure_ascii=False, indent=4)
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить файлы: {str(e)}")

    def clear_window(self):
        for widget in self.tk.winfo_children():
            widget.destroy()


# ============================================================================
# ФУНКЦИИ НАВИГАЦИИ
# ============================================================================

def show_main_menu():
    for widget in tk.winfo_children():
        widget.destroy()
    
    title = Label(tk, text="Менеджер проектов",
                  bg='#2c3e50', fg='white', font=('Arial', 16, 'bold'))
    title.pack(pady=20)
    
    RoundedButton(tk, "🆕 Новый проект", show_project_creator,
                 bg='#27ae60', hover_bg='#219a52')
    RoundedButton(tk, "📂 Загрузить проект", show_load_project,
                 bg='#3498db', hover_bg='#2980b9')
    
    # ----- НИЖНЯЯ ПАНЕЛЬ С ВЕРСИЕЙ (ЛЕВЫЙ НИЖНИЙ УГОЛ) -----
    bottom_frame = Frame(tk, bg='#2c3e50')
    bottom_frame.pack(side=BOTTOM, fill=X, pady=5, padx=10)
    
    version_label = Label(bottom_frame, text="version: 0.1 beta",
                          bg='#2c3e50', fg='#95a5a6', font=('Arial', 9))
    version_label.pack(side=LEFT)

def show_project_creator():
    creator = ProjectCreator(tk)
    creator.show()

def show_load_project():
    for widget in tk.winfo_children():
        widget.destroy()
    title = Label(tk, text="Загрузка проекта",
                  bg='#2c3e50', fg='white', font=('Arial', 16, 'bold'))
    title.pack(pady=20)

    projects_dir = "projects"
    if os.path.exists(projects_dir):
        projects = [d for d in os.listdir(projects_dir)
                   if os.path.isdir(os.path.join(projects_dir, d))]
    else:
        projects = []

    if projects:
        for project in projects:
            RoundedButton(tk, f"📁 {project}",
                        lambda p=project: show_project_details(p),
                        bg='#9b59b6', hover_bg='#8e44ad', width=250)
    else:
        Label(tk, text="Нет созданных проектов",
              bg='#2c3e50', fg='#95a5a6', font=('Arial', 12)).pack(pady=20)

    RoundedButton(tk, "⬅️ Назад", show_main_menu,
                 bg='#e74c3c', hover_bg='#c0392b')

def show_project_details(project_name):
    for widget in tk.winfo_children():
        widget.destroy()
    project_path = os.path.join("projects", project_name, "project.json")
    try:
        with open(project_path, 'r', encoding='utf-8') as f:
            project_data = json.load(f)

        Label(tk, text=f"Проект: {project_data['name']}",
              bg='#2c3e50', fg='white', font=('Arial', 16, 'bold')).pack(pady=20)
        Label(tk, text=f"Описание: {project_data['description']}",
              bg='#2c3e50', fg='white', font=('Arial', 12)).pack(pady=5)
        Label(tk, text=f"Дата создания: {project_data['created_at']}",
              bg='#2c3e50', fg='white', font=('Arial', 12)).pack(pady=5)

        button_frame = Frame(tk, bg='#2c3e50')
        button_frame.pack(pady=30)

        RoundedButton(button_frame, "🚀 Загрузить",
                     lambda: load_project_editor(project_name),
                     bg='#27ae60', hover_bg='#219a52', width=180, height=45)
        RoundedButton(button_frame, "🗑️ Удалить",
                     lambda: delete_project(project_name),
                     bg='#e74c3c', hover_bg='#c0392b', width=180, height=45)
        RoundedButton(button_frame, "⬅️ Назад", show_load_project,
                     bg='#3498db', hover_bg='#2980b9', width=180, height=45)

    except Exception as e:
        print(f"Ошибка загрузки проекта: {e}")

def load_project_editor(project_name):
    editor = ProjectEditor(tk, project_name)
    editor.show()

def delete_project(project_name):
    result = messagebox.askyesno("Подтверждение",
                                f"Вы уверены, что хотите удалить проект '{project_name}'?")
    if result:
        try:
            project_path = os.path.join("projects", project_name)
            shutil.rmtree(project_path)
            messagebox.showinfo("Успех", f"Проект '{project_name}' удален!")
            show_load_project()
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось удалить проект: {str(e)}")


# ============================================================================
# ЗАПУСК ПРИЛОЖЕНИЯ
# ============================================================================

if __name__ == "__main__":
    tk = Tk()
    tk.geometry('900x700')
    tk.title('Менеджер проектов')
    tk.configure(bg='#2c3e50')
    tk.resizable(True, True)

    show_main_menu()

    tk.mainloop()
