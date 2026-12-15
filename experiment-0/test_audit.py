import unittest
from audit import np, pd, fit, unit, residual, corr, dot, verify, MODELS, load_data, OUT

class Tests(unittest.TestCase):
    def test_geometry(self):
        rng = np.random.default_rng(45)
        d = rng.normal(size=(100,5))
        r = rng.normal(size=d.shape)
        np.testing.assert_allclose(dot(residual(r,d),d),0,atol=1e-12)
        np.testing.assert_allclose(residual(d*rng.normal(size=(100,1)),d),0,atol=1e-12)
        self.assertTrue(np.isnan(corr(np.ones(5),np.arange(5))))
        np.testing.assert_array_equal(residual(r,0*d),r)

    def test_logistic(self):
        rng = np.random.default_rng(67)
        x = rng.normal(size=(8,26,5))
        y = rng.choice([-1,1],size=(8,26))
        b = fit(x,y)
        np.testing.assert_allclose(fit(-x,-y),b,atol=1e-10)
        p = 1/(1+np.exp(-dot(x,b[:,None])))
        grad = b + (x*(p-(y+1)/2)[...,None]).sum(1)
        np.testing.assert_allclose(grad,0,atol=1e-9)

    def test_source_and_splits(self):
        verify()
        for model, n, count in zip(MODELS,[100,79],[1000,574]):
            data = list(load_data(model))
            self.assertEqual(len(data),n)
            self.assertEqual(sum(len(a[4]) for a in data),count)
            self.assertFalse(any(a[-1] or a[-2] for a in data))
            a = pd.read_csv(OUT/(model+'-characters.csv'))
            b = pd.read_csv(OUT/(model+'-checks-characters.csv'))
            self.assertListEqual(a.character.tolist(),b.character.tolist())
            np.testing.assert_allclose(a.choice_acc,b.winner,atol=1e-6)
            np.testing.assert_allclose(a.real_acc,b.residual_accuracy-b.residual_minus_real,atol=1e-6)
            np.testing.assert_allclose(a.real_behavior,a.perp_behavior-b.residual_r_change,atol=1e-6)

if __name__ == '__main__':
    unittest.main()
