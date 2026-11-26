import math
import unittest
import engineering as e

class Models(unittest.TestCase):
    def test_axial(self):
        s, strain, d = e.axial(10000, 1e-4, 200e9, 1)
        self.assertAlmostEqual(s, 100e6)
        self.assertAlmostEqual(strain, .0005)
        self.assertAlmostEqual(d, .0005)
    def test_simple_beam(self):
        m,s,d=e.beam(1000,2,200e9,1e-6,.05)
        self.assertAlmostEqual(m,500)
        self.assertAlmostEqual(s,25e6)
        self.assertAlmostEqual(d, 1/1200)
    def test_cantilever(self):
        m,s,d=e.beam(1000,2,200e9,1e-6,.05,'cantilever')
        self.assertAlmostEqual(m,2000)
        self.assertAlmostEqual(d, 1/75)
    def test_mohr(self):
        p,q,r,c,v=e.mohr(0,0,50)
        self.assertEqual((p,q,r,c),(50,-50,50,0))
        self.assertAlmostEqual(v,50*math.sqrt(3))
    def test_spring(self):
        k,d,t=e.spring(100,.004,.032,10,80e9)
        self.assertAlmostEqual(k,7812.5)
        self.assertAlmostEqual(d,.0128)
        self.assertGreater(t,8*100*.032/(math.pi*.004**3))
    def test_gas_heat(self):
        self.assertAlmostEqual(e.ideal_gas(1,287,300,1),86100)
        self.assertEqual(e.sensible_heat(2,1000,-10),-20000)
    def test_fem(self):
        for n in [1,2,10,100,1000]:
            for f in [-10000,0,10000]:
                x,u,s=e.bar_fem(f,1,1e-4,200e9,n)
                for xi,ui in zip(x,u): self.assertAlmostEqual(ui, f*xi/(1e-4*200e9),places=10)
                for si in s: self.assertTrue(math.isclose(si,f/1e-4,rel_tol=1e-8,abs_tol=1e-8))
    def test_invalid(self):
        with self.assertRaises(ValueError): e.axial(1,0,1,1)
        with self.assertRaises(ValueError): e.bar_fem(1,1,1,1,0)
        with self.assertRaises(ValueError): e.spring(1,1,1,1,1)
        with self.assertRaises(ValueError): e.mohr(float('nan'),0,0)

if __name__=='__main__': unittest.main()
