"""
Seed script - loads real Striver A2Z DSA Sheet questions into the database.
The live website uses JavaScript rendering so BeautifulSoup cannot read it;
this script provides the complete curated question bank instead.
"""
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from app.utils.database import init_db, get_db_context
from app.repositories.question_repository import QuestionRepository

# ── Full Striver A2Z question bank ────────────────────────────────────────────
QUESTIONS = [
    # ── Step 1: Learn the Basics ──────────────────────────────────────────────
    {"title": "Set Matrix Zeroes",          "topic": "Arrays",              "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/set-matrix-zeroes/"},
    {"title": "Pascal's Triangle",          "topic": "Arrays",              "difficulty": "Easy",   "platform": "LeetCode", "link": "https://leetcode.com/problems/pascals-triangle/"},
    {"title": "Next Permutation",           "topic": "Arrays",              "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/next-permutation/"},
    {"title": "Kadane's Algorithm",         "topic": "Arrays",              "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/maximum-subarray/"},
    {"title": "Sort Colors",               "topic": "Arrays",              "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/sort-colors/"},
    {"title": "Best Time to Buy and Sell Stock", "topic": "Arrays",        "difficulty": "Easy",   "platform": "LeetCode", "link": "https://leetcode.com/problems/best-time-to-buy-and-sell-stock/"},
    {"title": "Rotate Matrix",             "topic": "Arrays",              "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/rotate-image/"},
    {"title": "Merge Overlapping Intervals","topic": "Arrays",             "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/merge-intervals/"},
    {"title": "Merge Two Sorted Arrays",   "topic": "Arrays",              "difficulty": "Easy",   "platform": "LeetCode", "link": "https://leetcode.com/problems/merge-sorted-array/"},
    {"title": "Find Duplicate in Array",   "topic": "Arrays",              "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/find-the-duplicate-number/"},
    {"title": "Missing Number",            "topic": "Arrays",              "difficulty": "Easy",   "platform": "LeetCode", "link": "https://leetcode.com/problems/missing-number/"},
    {"title": "Count Inversions",          "topic": "Arrays",              "difficulty": "Hard",   "platform": "GFG",      "link": "https://practice.geeksforgeeks.org/problems/inversion-of-array-1587115620/1"},
    {"title": "Reverse Pairs",             "topic": "Arrays",              "difficulty": "Hard",   "platform": "LeetCode", "link": "https://leetcode.com/problems/reverse-pairs/"},
    {"title": "Two Sum",                   "topic": "Arrays",              "difficulty": "Easy",   "platform": "LeetCode", "link": "https://leetcode.com/problems/two-sum/"},
    {"title": "4 Sum",                     "topic": "Arrays",              "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/4sum/"},
    {"title": "Largest Subarray with 0 Sum","topic": "Arrays",             "difficulty": "Medium", "platform": "GFG",      "link": "https://practice.geeksforgeeks.org/problems/largest-subarray-with-0-sum/1"},
    {"title": "Count Subarrays with XOR K","topic": "Arrays",              "difficulty": "Medium", "platform": "GFG",      "link": "https://practice.geeksforgeeks.org/problems/subarrays-with-xor-k/1"},
    {"title": "Longest Consecutive Sequence","topic": "Arrays",            "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/longest-consecutive-sequence/"},

    # ── Step 2: Sorting ───────────────────────────────────────────────────────
    {"title": "Bubble Sort",               "topic": "Sorting",             "difficulty": "Easy",   "platform": "GFG",      "link": "https://practice.geeksforgeeks.org/problems/bubble-sort/1"},
    {"title": "Selection Sort",            "topic": "Sorting",             "difficulty": "Easy",   "platform": "GFG",      "link": "https://practice.geeksforgeeks.org/problems/selection-sort/1"},
    {"title": "Insertion Sort",            "topic": "Sorting",             "difficulty": "Easy",   "platform": "GFG",      "link": "https://practice.geeksforgeeks.org/problems/insertion-sort/1"},
    {"title": "Merge Sort",                "topic": "Sorting",             "difficulty": "Medium", "platform": "GFG",      "link": "https://practice.geeksforgeeks.org/problems/merge-sort/1"},
    {"title": "Quick Sort",                "topic": "Sorting",             "difficulty": "Medium", "platform": "GFG",      "link": "https://practice.geeksforgeeks.org/problems/quick-sort/1"},

    # ── Step 3: Binary Search ─────────────────────────────────────────────────
    {"title": "Binary Search",             "topic": "Binary Search",       "difficulty": "Easy",   "platform": "LeetCode", "link": "https://leetcode.com/problems/binary-search/"},
    {"title": "Lower Bound",               "topic": "Binary Search",       "difficulty": "Easy",   "platform": "GFG",      "link": "https://practice.geeksforgeeks.org/problems/floor-in-a-sorted-array-1587115620/1"},
    {"title": "Upper Bound",               "topic": "Binary Search",       "difficulty": "Easy",   "platform": "GFG",      "link": "https://practice.geeksforgeeks.org/problems/ceil-the-floor/1"},
    {"title": "Search Insert Position",    "topic": "Binary Search",       "difficulty": "Easy",   "platform": "LeetCode", "link": "https://leetcode.com/problems/search-insert-position/"},
    {"title": "Floor and Ceil in Sorted Array","topic": "Binary Search",   "difficulty": "Easy",   "platform": "GFG",      "link": "https://practice.geeksforgeeks.org/problems/ceil-the-floor/1"},
    {"title": "First and Last Position",   "topic": "Binary Search",       "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/find-first-and-last-position-of-element-in-sorted-array/"},
    {"title": "Search in Rotated Sorted Array","topic": "Binary Search",   "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/search-in-rotated-sorted-array/"},
    {"title": "Find Min in Rotated Sorted Array","topic": "Binary Search", "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/find-minimum-in-rotated-sorted-array/"},
    {"title": "Kth Element of Two Sorted Arrays","topic": "Binary Search", "difficulty": "Hard",   "platform": "GFG",      "link": "https://practice.geeksforgeeks.org/problems/k-th-element-of-two-sorted-array1317/1"},
    {"title": "Median of Two Sorted Arrays","topic": "Binary Search",      "difficulty": "Hard",   "platform": "LeetCode", "link": "https://leetcode.com/problems/median-of-two-sorted-arrays/"},
    {"title": "Aggressive Cows",           "topic": "Binary Search",       "difficulty": "Medium", "platform": "GFG",      "link": "https://practice.geeksforgeeks.org/problems/aggressive-cows/1"},
    {"title": "Book Allocation Problem",   "topic": "Binary Search",       "difficulty": "Hard",   "platform": "GFG",      "link": "https://practice.geeksforgeeks.org/problems/allocate-minimum-number-of-pages0937/1"},

    # ── Step 4: Strings ───────────────────────────────────────────────────────
    {"title": "Reverse Words in a String", "topic": "Strings",             "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/reverse-words-in-a-string/"},
    {"title": "Longest Palindromic Substring","topic": "Strings",          "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/longest-palindromic-substring/"},
    {"title": "Roman to Integer",          "topic": "Strings",             "difficulty": "Easy",   "platform": "LeetCode", "link": "https://leetcode.com/problems/roman-to-integer/"},
    {"title": "String to Integer (atoi)",  "topic": "Strings",             "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/string-to-integer-atoi/"},
    {"title": "Count and Say",             "topic": "Strings",             "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/count-and-say/"},
    {"title": "Anagram Check",             "topic": "Strings",             "difficulty": "Easy",   "platform": "LeetCode", "link": "https://leetcode.com/problems/valid-anagram/"},

    # ── Step 5: Linked List ───────────────────────────────────────────────────
    {"title": "Reverse Linked List",       "topic": "Linked List",         "difficulty": "Easy",   "platform": "LeetCode", "link": "https://leetcode.com/problems/reverse-linked-list/"},
    {"title": "Middle of Linked List",     "topic": "Linked List",         "difficulty": "Easy",   "platform": "LeetCode", "link": "https://leetcode.com/problems/middle-of-the-linked-list/"},
    {"title": "Detect Cycle in Linked List","topic": "Linked List",        "difficulty": "Easy",   "platform": "LeetCode", "link": "https://leetcode.com/problems/linked-list-cycle/"},
    {"title": "Find Start of Cycle",       "topic": "Linked List",         "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/linked-list-cycle-ii/"},
    {"title": "Palindrome Linked List",    "topic": "Linked List",         "difficulty": "Easy",   "platform": "LeetCode", "link": "https://leetcode.com/problems/palindrome-linked-list/"},
    {"title": "Remove Nth Node from End",  "topic": "Linked List",         "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/remove-nth-node-from-end-of-list/"},
    {"title": "Merge Two Sorted Lists",    "topic": "Linked List",         "difficulty": "Easy",   "platform": "LeetCode", "link": "https://leetcode.com/problems/merge-two-sorted-lists/"},
    {"title": "Merge K Sorted Lists",      "topic": "Linked List",         "difficulty": "Hard",   "platform": "LeetCode", "link": "https://leetcode.com/problems/merge-k-sorted-lists/"},
    {"title": "Add Two Numbers",           "topic": "Linked List",         "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/add-two-numbers/"},
    {"title": "Intersection of Two Linked Lists","topic": "Linked List",   "difficulty": "Easy",   "platform": "LeetCode", "link": "https://leetcode.com/problems/intersection-of-two-linked-lists/"},
    {"title": "Reverse Nodes in k-Group",  "topic": "Linked List",         "difficulty": "Hard",   "platform": "LeetCode", "link": "https://leetcode.com/problems/reverse-nodes-in-k-group/"},
    {"title": "Rotate Linked List",        "topic": "Linked List",         "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/rotate-list/"},
    {"title": "Flatten a Linked List",     "topic": "Linked List",         "difficulty": "Medium", "platform": "GFG",      "link": "https://practice.geeksforgeeks.org/problems/flattening-a-linked-list/1"},
    {"title": "Copy List with Random Pointer","topic": "Linked List",      "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/copy-list-with-random-pointer/"},

    # ── Step 6: Recursion & Backtracking ─────────────────────────────────────
    {"title": "Subsets",                   "topic": "Recursion",           "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/subsets/"},
    {"title": "Subsets II",                "topic": "Recursion",           "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/subsets-ii/"},
    {"title": "Combination Sum",           "topic": "Recursion",           "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/combination-sum/"},
    {"title": "Combination Sum II",        "topic": "Recursion",           "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/combination-sum-ii/"},
    {"title": "Permutations",              "topic": "Recursion",           "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/permutations/"},
    {"title": "N-Queens",                  "topic": "Backtracking",        "difficulty": "Hard",   "platform": "LeetCode", "link": "https://leetcode.com/problems/n-queens/"},
    {"title": "Sudoku Solver",             "topic": "Backtracking",        "difficulty": "Hard",   "platform": "LeetCode", "link": "https://leetcode.com/problems/sudoku-solver/"},
    {"title": "Word Search",               "topic": "Backtracking",        "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/word-search/"},
    {"title": "Rat in a Maze",             "topic": "Backtracking",        "difficulty": "Medium", "platform": "GFG",      "link": "https://practice.geeksforgeeks.org/problems/rat-in-a-maze-problem/1"},
    {"title": "M-Coloring Problem",        "topic": "Backtracking",        "difficulty": "Medium", "platform": "GFG",      "link": "https://practice.geeksforgeeks.org/problems/m-coloring-problem-1587115620/1"},

    # ── Step 7: Stack & Queue ─────────────────────────────────────────────────
    {"title": "Valid Parentheses",         "topic": "Stack & Queue",       "difficulty": "Easy",   "platform": "LeetCode", "link": "https://leetcode.com/problems/valid-parentheses/"},
    {"title": "Min Stack",                 "topic": "Stack & Queue",       "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/min-stack/"},
    {"title": "Next Greater Element",      "topic": "Stack & Queue",       "difficulty": "Easy",   "platform": "LeetCode", "link": "https://leetcode.com/problems/next-greater-element-i/"},
    {"title": "Trapping Rain Water",       "topic": "Stack & Queue",       "difficulty": "Hard",   "platform": "LeetCode", "link": "https://leetcode.com/problems/trapping-rain-water/"},
    {"title": "Largest Rectangle in Histogram","topic": "Stack & Queue",   "difficulty": "Hard",   "platform": "LeetCode", "link": "https://leetcode.com/problems/largest-rectangle-in-histogram/"},
    {"title": "Sliding Window Maximum",    "topic": "Stack & Queue",       "difficulty": "Hard",   "platform": "LeetCode", "link": "https://leetcode.com/problems/sliding-window-maximum/"},
    {"title": "LRU Cache",                 "topic": "Stack & Queue",       "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/lru-cache/"},

    # ── Step 8: Binary Trees ──────────────────────────────────────────────────
    {"title": "Binary Tree Inorder Traversal",  "topic": "Binary Trees",  "difficulty": "Easy",   "platform": "LeetCode", "link": "https://leetcode.com/problems/binary-tree-inorder-traversal/"},
    {"title": "Binary Tree Preorder Traversal", "topic": "Binary Trees",  "difficulty": "Easy",   "platform": "LeetCode", "link": "https://leetcode.com/problems/binary-tree-preorder-traversal/"},
    {"title": "Binary Tree Postorder Traversal","topic": "Binary Trees",  "difficulty": "Easy",   "platform": "LeetCode", "link": "https://leetcode.com/problems/binary-tree-postorder-traversal/"},
    {"title": "Level Order Traversal",     "topic": "Binary Trees",        "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/binary-tree-level-order-traversal/"},
    {"title": "Maximum Depth of Binary Tree","topic": "Binary Trees",      "difficulty": "Easy",   "platform": "LeetCode", "link": "https://leetcode.com/problems/maximum-depth-of-binary-tree/"},
    {"title": "Balanced Binary Tree",      "topic": "Binary Trees",        "difficulty": "Easy",   "platform": "LeetCode", "link": "https://leetcode.com/problems/balanced-binary-tree/"},
    {"title": "Diameter of Binary Tree",   "topic": "Binary Trees",        "difficulty": "Easy",   "platform": "LeetCode", "link": "https://leetcode.com/problems/diameter-of-binary-tree/"},
    {"title": "Maximum Path Sum",          "topic": "Binary Trees",        "difficulty": "Hard",   "platform": "LeetCode", "link": "https://leetcode.com/problems/binary-tree-maximum-path-sum/"},
    {"title": "Symmetric Tree",            "topic": "Binary Trees",        "difficulty": "Easy",   "platform": "LeetCode", "link": "https://leetcode.com/problems/symmetric-tree/"},
    {"title": "Lowest Common Ancestor",    "topic": "Binary Trees",        "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/lowest-common-ancestor-of-a-binary-tree/"},
    {"title": "Zigzag Level Order Traversal","topic": "Binary Trees",      "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/binary-tree-zigzag-level-order-traversal/"},
    {"title": "Boundary Traversal",        "topic": "Binary Trees",        "difficulty": "Medium", "platform": "GFG",      "link": "https://practice.geeksforgeeks.org/problems/boundary-traversal-of-binary-tree/1"},
    {"title": "Vertical Order Traversal",  "topic": "Binary Trees",        "difficulty": "Hard",   "platform": "LeetCode", "link": "https://leetcode.com/problems/vertical-order-traversal-of-a-binary-tree/"},

    # ── Step 9: BST ───────────────────────────────────────────────────────────
    {"title": "Search in BST",             "topic": "BST",                 "difficulty": "Easy",   "platform": "LeetCode", "link": "https://leetcode.com/problems/search-in-a-binary-search-tree/"},
    {"title": "Insert into BST",           "topic": "BST",                 "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/insert-into-a-binary-search-tree/"},
    {"title": "Delete Node in BST",        "topic": "BST",                 "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/delete-node-in-a-bst/"},
    {"title": "Kth Smallest in BST",       "topic": "BST",                 "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/kth-smallest-element-in-a-bst/"},
    {"title": "Validate BST",              "topic": "BST",                 "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/validate-binary-search-tree/"},
    {"title": "LCA of BST",                "topic": "BST",                 "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/lowest-common-ancestor-of-a-binary-search-tree/"},
    {"title": "Two Sum in BST",            "topic": "BST",                 "difficulty": "Easy",   "platform": "LeetCode", "link": "https://leetcode.com/problems/two-sum-iv-input-is-a-bst/"},

    # ── Step 10: Heap / Priority Queue ───────────────────────────────────────
    {"title": "Kth Largest Element",       "topic": "Heap",                "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/kth-largest-element-in-an-array/"},
    {"title": "Top K Frequent Elements",   "topic": "Heap",                "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/top-k-frequent-elements/"},
    {"title": "Find Median from Data Stream","topic": "Heap",              "difficulty": "Hard",   "platform": "LeetCode", "link": "https://leetcode.com/problems/find-median-from-data-stream/"},
    {"title": "K Closest Points to Origin","topic": "Heap",               "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/k-closest-points-to-origin/"},
    {"title": "Task Scheduler",            "topic": "Heap",                "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/task-scheduler/"},

    # ── Step 11: Graphs ───────────────────────────────────────────────────────
    {"title": "Number of Islands",         "topic": "Graphs",              "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/number-of-islands/"},
    {"title": "BFS of Graph",              "topic": "Graphs",              "difficulty": "Easy",   "platform": "GFG",      "link": "https://practice.geeksforgeeks.org/problems/bfs-traversal-of-graph/1"},
    {"title": "DFS of Graph",              "topic": "Graphs",              "difficulty": "Easy",   "platform": "GFG",      "link": "https://practice.geeksforgeeks.org/problems/depth-first-traversal-for-a-graph/1"},
    {"title": "Detect Cycle in Undirected Graph","topic": "Graphs",        "difficulty": "Medium", "platform": "GFG",      "link": "https://practice.geeksforgeeks.org/problems/detect-cycle-in-an-undirected-graph/1"},
    {"title": "Detect Cycle in Directed Graph","topic": "Graphs",          "difficulty": "Medium", "platform": "GFG",      "link": "https://practice.geeksforgeeks.org/problems/detect-cycle-in-a-directed-graph/1"},
    {"title": "Topological Sort",          "topic": "Graphs",              "difficulty": "Medium", "platform": "GFG",      "link": "https://practice.geeksforgeeks.org/problems/topological-sort/1"},
    {"title": "Dijkstra's Algorithm",      "topic": "Graphs",              "difficulty": "Medium", "platform": "GFG",      "link": "https://practice.geeksforgeeks.org/problems/implementing-dijkstra-set-1-adjacency-matrix/1"},
    {"title": "Bellman-Ford Algorithm",    "topic": "Graphs",              "difficulty": "Medium", "platform": "GFG",      "link": "https://practice.geeksforgeeks.org/problems/distance-from-the-source-bellman-ford-algorithm/1"},
    {"title": "Floyd Warshall",            "topic": "Graphs",              "difficulty": "Medium", "platform": "GFG",      "link": "https://practice.geeksforgeeks.org/problems/implementing-floyd-warshall2042/1"},
    {"title": "Minimum Spanning Tree - Prim","topic": "Graphs",            "difficulty": "Medium", "platform": "GFG",      "link": "https://practice.geeksforgeeks.org/problems/minimum-spanning-tree/1"},
    {"title": "Kruskal's Algorithm",       "topic": "Graphs",              "difficulty": "Medium", "platform": "GFG",      "link": "https://practice.geeksforgeeks.org/problems/minimum-spanning-tree/1"},
    {"title": "Clone Graph",               "topic": "Graphs",              "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/clone-graph/"},
    {"title": "Word Ladder",               "topic": "Graphs",              "difficulty": "Hard",   "platform": "LeetCode", "link": "https://leetcode.com/problems/word-ladder/"},

    # ── Step 12: Dynamic Programming ─────────────────────────────────────────
    {"title": "Climbing Stairs",           "topic": "Dynamic Programming", "difficulty": "Easy",   "platform": "LeetCode", "link": "https://leetcode.com/problems/climbing-stairs/"},
    {"title": "Frog Jump",                 "topic": "Dynamic Programming", "difficulty": "Easy",   "platform": "GFG",      "link": "https://practice.geeksforgeeks.org/problems/minimal-cost/1"},
    {"title": "House Robber",              "topic": "Dynamic Programming", "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/house-robber/"},
    {"title": "House Robber II",           "topic": "Dynamic Programming", "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/house-robber-ii/"},
    {"title": "Longest Common Subsequence","topic": "Dynamic Programming", "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/longest-common-subsequence/"},
    {"title": "Longest Increasing Subsequence","topic": "Dynamic Programming","difficulty": "Medium","platform": "LeetCode","link": "https://leetcode.com/problems/longest-increasing-subsequence/"},
    {"title": "0/1 Knapsack",              "topic": "Dynamic Programming", "difficulty": "Medium", "platform": "GFG",      "link": "https://practice.geeksforgeeks.org/problems/0-1-knapsack-problem0945/1"},
    {"title": "Coin Change",               "topic": "Dynamic Programming", "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/coin-change/"},
    {"title": "Coin Change II",            "topic": "Dynamic Programming", "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/coin-change-ii/"},
    {"title": "Edit Distance",             "topic": "Dynamic Programming", "difficulty": "Hard",   "platform": "LeetCode", "link": "https://leetcode.com/problems/edit-distance/"},
    {"title": "Partition Equal Subset Sum","topic": "Dynamic Programming", "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/partition-equal-subset-sum/"},
    {"title": "Matrix Chain Multiplication","topic": "Dynamic Programming","difficulty": "Hard",   "platform": "GFG",      "link": "https://practice.geeksforgeeks.org/problems/matrix-chain-multiplication0303/1"},
    {"title": "Palindrome Partitioning",   "topic": "Dynamic Programming", "difficulty": "Hard",   "platform": "LeetCode", "link": "https://leetcode.com/problems/palindrome-partitioning-ii/"},
    {"title": "Word Break",                "topic": "Dynamic Programming", "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/word-break/"},
    {"title": "Maximum Product Subarray",  "topic": "Dynamic Programming", "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/maximum-product-subarray/"},
    {"title": "Burst Balloons",            "topic": "Dynamic Programming", "difficulty": "Hard",   "platform": "LeetCode", "link": "https://leetcode.com/problems/burst-balloons/"},

    # ── Step 13: Greedy ───────────────────────────────────────────────────────
    {"title": "N Meetings in One Room",    "topic": "Greedy",              "difficulty": "Easy",   "platform": "GFG",      "link": "https://practice.geeksforgeeks.org/problems/n-meetings-in-one-room-1587115620/1"},
    {"title": "Minimum Platforms",         "topic": "Greedy",              "difficulty": "Medium", "platform": "GFG",      "link": "https://practice.geeksforgeeks.org/problems/minimum-number-of-platforms-required-for-a-railway2101/1"},
    {"title": "Job Sequencing Problem",    "topic": "Greedy",              "difficulty": "Medium", "platform": "GFG",      "link": "https://practice.geeksforgeeks.org/problems/job-sequencing-problem-1587115620/1"},
    {"title": "Fractional Knapsack",       "topic": "Greedy",              "difficulty": "Medium", "platform": "GFG",      "link": "https://practice.geeksforgeeks.org/problems/fractional-knapsack-1587115620/1"},
    {"title": "Jump Game",                 "topic": "Greedy",              "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/jump-game/"},
    {"title": "Jump Game II",              "topic": "Greedy",              "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/jump-game-ii/"},
    {"title": "Candy",                     "topic": "Greedy",              "difficulty": "Hard",   "platform": "LeetCode", "link": "https://leetcode.com/problems/candy/"},

    # ── Step 14: Tries ────────────────────────────────────────────────────────
    {"title": "Implement Trie",            "topic": "Tries",               "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/implement-trie-prefix-tree/"},
    {"title": "Word Search II",            "topic": "Tries",               "difficulty": "Hard",   "platform": "LeetCode", "link": "https://leetcode.com/problems/word-search-ii/"},
    {"title": "Maximum XOR of Two Numbers","topic": "Tries",               "difficulty": "Medium", "platform": "LeetCode", "link": "https://leetcode.com/problems/maximum-xor-of-two-numbers-in-an-array/"},
]


def seed():
    print("=" * 55)
    print("   Seeding DSA Questions into Database")
    print("=" * 55)

    init_db()

    with get_db_context() as db:
        repo = QuestionRepository(db)

        existing = repo.get_question_count()
        if existing > 0:
            print(f"\n  Database already has {existing} questions.")
            ans = input("  Re-seed and overwrite? (y/n): ").strip().lower()
            if ans != "y":
                print("  Skipped.")
                return

            # Clear existing questions
            from app.models.question import Question
            db.query(Question).delete()
            db.commit()
            print("  Old questions cleared.")

        saved = 0
        for idx, q in enumerate(QUESTIONS, start=1):
            try:
                repo.create_question(
                    title=q["title"],
                    topic=q["topic"],
                    difficulty=q["difficulty"],
                    order_index=idx,
                    problem_link=q["link"],
                    platform=q["platform"],
                )
                saved += 1
            except Exception as e:
                print(f"  WARN: Could not save '{q['title']}': {e}")

    # Summary
    easy   = sum(1 for q in QUESTIONS if q["difficulty"] == "Easy")
    medium = sum(1 for q in QUESTIONS if q["difficulty"] == "Medium")
    hard   = sum(1 for q in QUESTIONS if q["difficulty"] == "Hard")

    print(f"\n  Saved {saved} questions  ({easy} Easy / {medium} Medium / {hard} Hard)")

    topics = {}
    for q in QUESTIONS:
        topics[q["topic"]] = topics.get(q["topic"], 0) + 1
    print("\n  Topics loaded:")
    for t, c in topics.items():
        print(f"    - {t}: {c} questions")

    print("\n  Done! Run  python main.py  to start the server.")
    print("=" * 55)


if __name__ == "__main__":
    seed()
