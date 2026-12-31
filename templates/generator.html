import random


QUESTION_BANK = {
    "Mathematics": [
        {
            "topic": "Algebra",
            "difficulty": "Easy",
            "prompt": "Solve for x: 3x + 5 = 20.",
            "options": ["3", "5", "7", "15"],
            "answer_index": 1,
            "explanation": "Subtract 5 from both sides to get 3x = 15, then divide by 3.",
        },
        {
            "topic": "Algebra",
            "difficulty": "Medium",
            "prompt": "What is the factorisation of x² - 9?",
            "options": ["(x - 9)(x + 1)", "(x - 3)(x + 3)", "(x - 3)²", "(x + 9)(x - 1)"],
            "answer_index": 1,
            "explanation": "This is a difference of squares: a² - b² = (a - b)(a + b).",
        },
        {
            "topic": "Geometry",
            "difficulty": "Easy",
            "prompt": "What is the sum of the interior angles of a triangle?",
            "options": ["90°", "180°", "270°", "360°"],
            "answer_index": 1,
            "explanation": "The interior angles of every Euclidean triangle sum to 180 degrees.",
        },
        {
            "topic": "Statistics",
            "difficulty": "Medium",
            "prompt": "What is the mean of 4, 6, 8, and 10?",
            "options": ["6", "7", "8", "28"],
            "answer_index": 1,
            "explanation": "Add the values (28) and divide by the four observations.",
        },
        {
            "topic": "Number Systems",
            "difficulty": "Hard",
            "prompt": "Which number is irrational?",
            "options": ["0.25", "√2", "7/8", "−3"],
            "answer_index": 1,
            "explanation": "√2 cannot be expressed as a ratio of two integers.",
        },
    ],
    "Science": [
        {
            "topic": "Physics",
            "difficulty": "Easy",
            "prompt": "What is the SI unit of force?",
            "options": ["Joule", "Watt", "Newton", "Pascal"],
            "answer_index": 2,
            "explanation": "Force is measured in newtons (N), equivalent to kg·m/s².",
        },
        {
            "topic": "Biology",
            "difficulty": "Easy",
            "prompt": "Which organelle is the primary site of photosynthesis?",
            "options": ["Mitochondrion", "Chloroplast", "Ribosome", "Nucleus"],
            "answer_index": 1,
            "explanation": "Chloroplasts contain chlorophyll, which captures light energy.",
        },
        {
            "topic": "Chemistry",
            "difficulty": "Medium",
            "prompt": "What is the approximate pH of pure water at room temperature?",
            "options": ["2", "5", "7", "12"],
            "answer_index": 2,
            "explanation": "Pure water is neutral, with a pH close to 7 at room temperature.",
        },
        {
            "topic": "Physics",
            "difficulty": "Medium",
            "prompt": "Which law states that energy cannot be created or destroyed?",
            "options": ["Newton's first law", "Conservation of energy", "Ohm's law", "Boyle's law"],
            "answer_index": 1,
            "explanation": "The law of conservation of energy says total energy in an isolated system remains constant.",
        },
        {
            "topic": "Biology",
            "difficulty": "Hard",
            "prompt": "Which molecule carries genetic instructions from DNA to a ribosome?",
            "options": ["mRNA", "ATP", "Lipid", "Glycogen"],
            "answer_index": 0,
            "explanation": "Messenger RNA carries a transcribed genetic code to ribosomes for translation.",
        },
    ],
    "Computer Science": [
        {
            "topic": "Python",
            "difficulty": "Easy",
            "prompt": "Which Python type stores an ordered, mutable sequence?",
            "options": ["tuple", "list", "str", "frozenset"],
            "answer_index": 1,
            "explanation": "Lists preserve order and allow their elements to be changed.",
        },
        {
            "topic": "Python",
            "difficulty": "Medium",
            "prompt": "What does `len({'a': 1, 'b': 2})` return?",
            "options": ["1", "2", "4", "An error"],
            "answer_index": 1,
            "explanation": "For a dictionary, len() returns the number of keys.",
        },
        {
            "topic": "Algorithms",
            "difficulty": "Medium",
            "prompt": "What is the average time complexity of binary search on a sorted array?",
            "options": ["O(1)", "O(log n)", "O(n)", "O(n²)"],
            "answer_index": 1,
            "explanation": "Each comparison halves the remaining search interval.",
        },
        {
            "topic": "Databases",
            "difficulty": "Hard",
            "prompt": "Which SQL constraint prevents duplicate values in a column?",
            "options": ["DEFAULT", "UNIQUE", "CHECK", "INDEX ONLY"],
            "answer_index": 1,
            "explanation": "A UNIQUE constraint rejects duplicate values (subject to database NULL semantics).",
        },
        {
            "topic": "Web Development",
            "difficulty": "Easy",
            "prompt": "What does HTTP status code 404 mean?",
            "options": ["Request succeeded", "Resource not found", "Server created resource", "Authentication succeeded"],
            "answer_index": 1,
            "explanation": "404 indicates that the requested resource could not be found.",
        },
    ],
    "History": [
        {
            "topic": "World History",
            "difficulty": "Easy",
            "prompt": "In which year did the Second World War end?",
            "options": ["1918", "1939", "1945", "1950"],
            "answer_index": 2,
            "explanation": "The war ended in 1945 after the surrender of Germany and Japan.",
        },
        {
            "topic": "World History",
            "difficulty": "Medium",
            "prompt": "The Renaissance began in which European country?",
            "options": ["France", "Italy", "Spain", "England"],
            "answer_index": 1,
            "explanation": "The Renaissance began in Italy, especially in cities such as Florence.",
        },
        {
            "topic": "Civics",
            "difficulty": "Medium",
            "prompt": "What is the primary purpose of a constitution?",
            "options": ["Set retail prices", "Define government structure and rights", "Record weather", "Replace all legislation"],
            "answer_index": 1,
            "explanation": "A constitution establishes a system of government and fundamental principles and rights.",
        },
        {
            "topic": "World History",
            "difficulty": "Hard",
            "prompt": "The Magna Carta was sealed in which year?",
            "options": ["1066", "1215", "1492", "1776"],
            "answer_index": 1,
            "explanation": "King John sealed the Magna Carta in 1215.",
        },
    ],
}


def generate_questions(subject, topic, difficulty, count):
    """Return local-bank questions, prioritizing the requested topic and level."""
    bank = QUESTION_BANK.get(subject, QUESTION_BANK["Computer Science"])
    topic_matches = [q for q in bank if topic.casefold() in q["topic"].casefold()
                     or q["topic"].casefold() in topic.casefold()]
    pool = topic_matches or bank
    level_matches = [q for q in pool if q["difficulty"] == difficulty]
    pool = level_matches or pool
    shuffled = list(pool)
    random.SystemRandom().shuffle(shuffled)
    result = []
    while len(result) < count:
        question = dict(shuffled[len(result) % len(shuffled)])
        question["options"] = list(question["options"])
        result.append(question)
    return result
