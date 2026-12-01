"""Run with: python3 -m unittest discover -s code -v   (from the repo root)."""

import heapq
import random
import unittest

from structures import (
    BST, DynamicArray, FenwickTree, HashMap, LinkedList, LRUCache, MinHeap,
    Queue, Stack, Trie, UnionFind, bfs_shortest_path, binary_search, dijkstra,
    topological_sort,
)


class TestLinear(unittest.TestCase):
    def test_dynamic_array(self):
        a = DynamicArray()
        for i in range(100):
            a.append(i)
        self.assertEqual(len(a), 100)
        self.assertEqual(a[42], 42)
        a[0] = "x"
        self.assertEqual(a[0], "x")
        for _ in range(99):
            a.pop()
        self.assertEqual(len(a), 1)
        with self.assertRaises(IndexError):
            a[5]

    def test_linked_list(self):
        ll = LinkedList([1, 2, 3])
        ll.prepend(0)
        ll.append(4)
        self.assertEqual(list(ll), [0, 1, 2, 3, 4])
        self.assertTrue(ll.remove(4))
        self.assertFalse(ll.remove(99))
        ll.append(5)  # tail must still be valid after removing old tail
        ll.reverse()
        self.assertEqual(list(ll), [5, 3, 2, 1, 0])
        ll.append(-1)
        self.assertEqual(list(ll)[-1], -1)

    def test_stack_queue(self):
        s, q = Stack(), Queue()
        for i in range(5):
            s.push(i)
            q.enqueue(i)
        self.assertEqual([s.pop() for _ in range(5)], [4, 3, 2, 1, 0])
        self.assertEqual([q.dequeue() for _ in range(5)], [0, 1, 2, 3, 4])
        with self.assertRaises(IndexError):
            q.dequeue()


class TestHashingAndTrees(unittest.TestCase):
    def test_hash_map_matches_dict(self):
        rng = random.Random(1)
        hm, ref = HashMap(), {}
        for _ in range(2000):
            k = rng.randint(0, 300)
            op = rng.random()
            if op < 0.6:
                hm.put(k, k * 2)
                ref[k] = k * 2
            else:
                self.assertEqual(hm.delete(k), ref.pop(k, None) is not None)
        self.assertEqual(len(hm), len(ref))
        for k, v in ref.items():
            self.assertEqual(hm.get(k), v)

    def test_min_heap_sorts(self):
        rng = random.Random(2)
        data = [rng.randint(-50, 50) for _ in range(300)]
        h = MinHeap(data[:100])
        for x in data[100:]:
            h.push(x)
        self.assertEqual([h.pop() for _ in range(len(h))], sorted(data))

    def test_bst(self):
        keys = [50, 30, 70, 20, 40, 60, 80, 35]
        t = BST(keys)
        self.assertEqual(t.inorder(), sorted(keys))
        self.assertIn(35, t)
        t.delete(30)  # node with two children
        t.delete(80)  # leaf
        self.assertEqual(t.inorder(), [20, 35, 40, 50, 60, 70])
        self.assertNotIn(30, t)

    def test_trie(self):
        t = Trie()
        for w in ["car", "cart", "dog"]:
            t.insert(w)
        self.assertTrue(t.search("car"))
        self.assertFalse(t.search("ca"))
        self.assertTrue(t.starts_with("ca"))
        self.assertFalse(t.starts_with("z"))


class TestAdvanced(unittest.TestCase):
    def test_union_find(self):
        uf = UnionFind(6)
        uf.union(0, 1)
        uf.union(1, 2)
        uf.union(3, 4)
        self.assertEqual(uf.find(0), uf.find(2))
        self.assertNotEqual(uf.find(0), uf.find(3))
        self.assertFalse(uf.union(0, 2))
        self.assertEqual(uf.components, 3)

    def test_fenwick(self):
        rng = random.Random(3)
        arr = [0] * 50
        ft = FenwickTree(50)
        for _ in range(500):
            i, d = rng.randrange(50), rng.randint(-5, 5)
            arr[i] += d
            ft.add(i, d)
            lo = rng.randrange(50)
            hi = rng.randrange(lo, 50)
            self.assertEqual(ft.range_sum(lo, hi), sum(arr[lo:hi + 1]))

    def test_lru(self):
        c = LRUCache(2)
        c.put("a", 1)
        c.put("b", 2)
        c.get("a")
        c.put("c", 3)  # evicts b
        self.assertIsNone(c.get("b"))
        self.assertEqual(c.get("a"), 1)
        self.assertEqual(c.get("c"), 3)


class TestAlgorithms(unittest.TestCase):
    def test_bfs(self):
        g = {"A": ["B", "C"], "B": ["D"], "C": ["D"], "D": ["E"]}
        self.assertEqual(bfs_shortest_path(g, "A", "E"), ["A", "B", "D", "E"])
        self.assertIsNone(bfs_shortest_path(g, "E", "A"))

    def test_dijkstra(self):
        g = {"s": [("a", 4), ("b", 1)], "b": [("a", 2), ("c", 5)], "a": [("c", 1)]}
        self.assertEqual(dijkstra(g, "s"), {"s": 0, "b": 1, "a": 3, "c": 4})

    def test_topological_sort(self):
        g = {"shirt": ["tie"], "tie": ["jacket"], "pants": ["shoes", "jacket"]}
        order = topological_sort(g)
        for u, vs in g.items():
            for v in vs:
                self.assertLess(order.index(u), order.index(v))
        with self.assertRaises(ValueError):
            topological_sort({1: [2], 2: [1]})

    def test_binary_search(self):
        a = list(range(0, 100, 3))
        for i, x in enumerate(a):
            self.assertEqual(binary_search(a, x), i)
        self.assertEqual(binary_search(a, 1), -1)
        self.assertEqual(binary_search([], 1), -1)


if __name__ == "__main__":
    unittest.main()
