import unittest
import warnings

import numpy as np
from numpy.testing import assert_almost_equal, assert_array_equal

import lmoments3 as lm
from lmoments3 import distr, stats
from lmoments3.tests import DistributionTestCase


class TestLmoments(unittest.TestCase):
    def test_samlmu(self):
        testdata = np.array([2.0, 3.0, 4.0, 2.4, 5.5, 1.2, 5.4, 2.2, 7.1, 1.3, 1.5])
        expected = [3.23636364, 1.14181818, 0.27388535, 0.02335456, -0.04246285]
        result = lm.lmom_ratios(testdata)
        assert_almost_equal(result, expected)
        # Ensure input was not modified by `lmom_ratios`.
        assert all(testdata[-3:] == [7.1, 1.3, 1.5])

    def test_aic(self):
        data = [
            1.0,
            2.0,
            3.0,
            4.0,
            5.0,
            6.0,
            7.0,
            2.4,
            3.5,
            1.4,
            6.5,
            1.2,
            6.8,
            5.4,
            3.4,
        ]
        gamfit = distr.gam.lmom_fit(data)
        stats.AIC(data, "gam", gamfit)


class TestExp(DistributionTestCase):
    dist = "exp"
    paras = {"loc": 0.9527273, "scale": 2.2836364}
    correct_fit = [0.9527273, 2.2836364]
    correct_qua = [1.462306, 2.535623, 4.628098]
    correct_lmr = [3.2363636, 1.1418182, 0.3333333, 0.1666667]
    correct_cdf = [0.3678311, 0.8300571, 0.9543151]
    correct_pdf = [0.11530621, 0.07441766, 0.04802853, 0.03099720]
    correct_lmom = [3.2363636, 1.1418182, 0.3806061, 0.1903030, 0.1141818]
    correct_nlogl = 20.0834598


class TestGam(DistributionTestCase):
    dist = "gam"
    nmom = 4
    # The location parameter is not used for the gamma distribution, so len(paras) should actually return 2, for example
    # for calculating degrees of freedom etc.
    # TODO: find a nice way of dealing with this issue
    paras = {"a": 2.295206, "loc": 0, "scale": 1.410054}
    correct_fit = [2.295206, 1.410054]
    correct_qua = [1.447838, 2.780422, 4.766705]
    correct_lmr = [3.2363636, 1.1418181, 0.2186287, 0.1387734]
    correct_cdf = [0.3278764, 0.8222726, 0.9653452]
    correct_pdf = [0.13789672, 0.09058866, 0.05644576, 0.03391116]
    correct_lmom = [3.2363636, 1.1418181, 0.2496342, 0.1584540]
    correct_nlogl = 21.2839951


class TestGev(DistributionTestCase):
    dist = "gev"
    paras = {"loc": 2.1792884, "scale": 1.3956404, "c": -0.1555609}
    correct_fit = [2.1792884, 1.3956404, -0.1555609]
    correct_qua = [1.539112, 2.705672, 4.537048]
    correct_lmr = [3.2363636, 1.1418182, 0.2738854, 0.1998461]
    correct_cdf = [0.3202800, 0.8415637, 0.9606184]
    correct_pdf = [0.13388363, 0.07913309, 0.04637529, 0.02757391]
    correct_lmom = [3.2363636, 1.1418182, 0.3127273, 0.2281879, 0.1209980]
    correct_nlogl = 21.2807575


class TestGlo(DistributionTestCase):
    dist = "glo"
    paras = {"loc": 2.7406580, "scale": 1.0060517, "k": -0.2738854}
    correct_fit = [2.7406580, 1.0060517, -0.2738854]
    correct_qua = [1.580189, 2.740658, 4.437061]
    correct_lmr = [3.2363636, 1.1418182, 0.2738854, 0.2291777]
    correct_cdf = [0.3052960, 0.8519915, 0.9624759]
    correct_pdf = [0.14033225, 0.07760825, 0.04294245, 0.02463028]
    correct_lmom = [3.2363636, 1.1418182, 0.3127273, 0.2616792, 0.1439873]
    correct_nlogl = 21.6538832


class TestGloSupport(unittest.TestCase):
    """Outside the support (``1 - k*x <= 0``) the CDF is 0 or 1, as in Hosking's CDFGLO.

    Most calls run with warnings as errors. The old code warned from the power in
    ``_cdf`` and ``_pdf`` ("invalid value encountered in power" outside the support,
    "divide by zero encountered in power" at the lower end for ``k < 0``) and
    reported an unbounded support.
    """

    def test_cdf_below_support_of_fitted_distribution(self):
        sample = np.array([1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 9.0, 12.0, 20.0])
        params = distr.glo.lmom_fit(sample)
        end = params["loc"] + params["scale"] / params["k"]
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            cdf = distr.glo(**params).cdf(end - 1)
        self.assertEqual(cdf, 0.0)

    def test_cdf_and_pdf_outside_support_for_both_signs(self):
        # loc=1, scale=2: the support is (-4, inf) for k=-0.4 and (-inf, 6) for k=0.4.
        kwds = dict(k=[-0.4, 0.4], loc=1, scale=2)
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            cdf = distr.glo.cdf([-5, 7], **kwds)
            pdf = distr.glo.pdf([-5, 7], **kwds)
        assert_array_equal(cdf, [0, 1])
        assert_array_equal(pdf, [0, 0])

    def test_cdf_at_the_end_of_the_support(self):
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            cdf = distr.glo.cdf([-4, 6], k=[-0.4, 0.4], loc=1, scale=2)
        assert_array_equal(cdf, [0, 1])

    def test_support(self):
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            self.assertEqual(distr.glo.support(k=-0.5, loc=1, scale=2), (-3, np.inf))
            self.assertEqual(distr.glo.support(k=0.5, loc=1, scale=2), (-np.inf, 5))
            self.assertEqual(distr.glo.support(k=0, loc=1, scale=2), (-np.inf, np.inf))

    def test_support_of_frozen_distribution_with_scalar_k_zero(self):
        # A frozen distribution passes the shape to _get_support as a Python scalar.
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            support = distr.glo(k=0).support()
        self.assertEqual(support, (-np.inf, np.inf))

    def test_support_end_is_computed_in_float64(self):
        k = np.float32(0.4)
        self.assertEqual(distr.glo.support(k=k)[1], 1 / float(k))

    def test_support_of_subnormal_shape_does_not_warn(self):
        # 1 / k overflows to inf, which is the right end for a shape this close to 0.
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            support = distr.glo.support(k=1e-310)
        self.assertEqual(support, (-np.inf, np.inf))

    def test_nnlf_is_inf_outside_support(self):
        self.assertEqual(distr.glo.nnlf([-5.0], k=-0.4, loc=1, scale=2), np.inf)

    def test_entropy(self):
        # Exactly 2 + log(scale) for every k, including shapes near 0 where
        # integrating to the far end of the support (1/k) misses the mass.
        k = [-0.4, -0.01, -0.005, 0, 0.005, 0.01, 0.4]
        assert_almost_equal(distr.glo.entropy(k=k, scale=2), 2 + np.log(2))

    def test_expect_integrates_over_the_support(self):
        # The default limits are the support. A small scale must not lose mass, and a
        # function defined only on the support (log, on (5, inf)) is not evaluated outside it.
        assert_almost_equal(
            distr.glo.expect(lambda x: 1.0, args=(0.4,), scale=1e-3), 1.0
        )
        self.assertTrue(np.isfinite(distr.glo(k=-0.4, loc=10, scale=2).expect(np.log)))


class TestGno(DistributionTestCase):
    dist = "gno"
    paras = {"loc": 2.6888917, "scale": 1.7664322, "k": -0.5707506}
    correct_fit = [2.6888917, 1.7664322, -0.5707506]
    correct_qua = [1.508372, 2.688892, 4.597378]
    correct_lmr = [3.2363636, 1.1418182, 0.2738848, 0.1818274]
    correct_cdf = [0.3295539, 0.8357710, 0.9599970]
    correct_pdf = [0.13099439, 0.08020770, 0.04842820, 0.02933547]
    correct_lmom = [3.2363636, 1.1418182, 0.3127266, 0.2076140, 0.1104614]
    correct_nlogl = 21.1009750


class TestGpa(DistributionTestCase):
    dist = "gpa"
    paras = {
        "loc": 0.7928727,
        "scale": 2.7855796,
        "c": -0.1400000,
    }  # Note: `c` parameter needs to be negated!
    correct_fit = [0.7928727, 2.7855796, 0.1400000]
    correct_qua = [1.404848, 2.632964, 4.806899]
    correct_lmr = [3.2363636, 1.1418182, 0.2738854, 0.1230499]
    correct_cdf = [0.3604888, 0.8167330, 0.9597484]
    correct_pdf = [0.12194724, 0.08343282, 0.05567275, 0.03610412]
    correct_lmom = [3.23636364, 1.14181818, 0.31272727, 0.14050066, 0.07817741]
    correct_nlogl = 20.5492690


class TestGum(DistributionTestCase):
    dist = "gum"
    paras = {"loc": 2.285519, "scale": 1.647295}
    correct_fit = [2.285519, 1.647295]
    correct_qua = [1.501596, 2.889274, 4.756363]
    correct_lmr = [3.236363, 1.141818, 0.169925, 0.150375]
    correct_cdf = [0.3044484, 0.8249232, 0.9693322]
    correct_pdf = [0.15060460, 0.09638151, 0.05733088, 0.03276992]
    correct_lmom = [3.2363635, 1.1418182, 0.1940235, 0.1717009, 0.0637914]
    correct_nlogl = 21.7261232


class TestKap(DistributionTestCase):
    dist = "kap"
    paras = {"loc": -9.0633543, "scale": 17.0127900, "k": 0.9719618, "h": 2.4727933}
    correct_fit = [-9.0633543, 17.0127900, 0.9719618, 2.4727933]
    correct_qua = [1.311688, 2.454434, 5.286237]
    correct_lmr = [3.23636364, 1.14181818, 0.27388545, 0.02335466]
    correct_cdf = [0.4185230, 0.7772538, 0.9769973]
    correct_pdf = [0.09794121, 0.08128701, 0.07022161, 0.06197593]
    # This cannot be correct if lmr is correct
    # correct_lmom = [3.236364, 1.141818, 0.09662925, 0.008239735, 0.00005919404]
    correct_lmom = [
        3.236364,
        1.141818,
        0.31272738604748096,
        0.0266667753757188,
        1.91576195e-04,
    ]

    correct_nlogl = 18.2664498


class TestNor(DistributionTestCase):
    dist = "nor"
    paras = {"loc": 3.236364, "scale": 2.023820}
    correct_fit = [3.236364, 2.023820]
    correct_qua = [1.533074, 3.236364, 4.939654]
    correct_lmr = [3.2363636, 1.1418182, 0.0000000, 0.1226017]
    correct_cdf = [0.2706309, 0.8082428, 0.9907083]
    correct_pdf = [0.18357864, 0.13484509, 0.07759170, 0.03497539]
    correct_lmom = [3.2363636, 1.1418182, 0.0000000, 0.1399889, 0.0000000]
    correct_nlogl = 22.6955677


class TestPe3(DistributionTestCase):
    dist = "pe3"
    nmom = 4
    paras = {"loc": 3.236364, "scale": 2.199489, "skew": 1.646184}
    correct_fit = [3.236364, 2.199489, 1.646184]
    correct_qua = [1.447672, 2.663015, 4.705896]
    correct_lmr = [3.2363636, 1.1418182, 0.2738845, 0.1498865]
    correct_cdf = [0.3462110, 0.8258929, 0.9597978]
    correct_pdf = [0.12681904, 0.08243435, 0.05226950, 0.03260397]
    correct_lmom = [3.2363636, 1.1418182, 0.3127263, 0.1711432]
    correct_nlogl = 20.8203581


class TestWak(DistributionTestCase):
    dist = "wak"
    paras = {"loc": 0.7928727, "scale": 2.7855796, "beta": 0.14, "gamma": 0, "delta": 0}
    correct_fit = [0.7928727, 2.7855796, 0.1400000, 0.0000000, 0.0000000]
    correct_qua = [1.404848, 2.632964, 4.806899]
    correct_lmr = [3.2363636, 1.1418182, 0.2738854, 0.1230499]
    correct_cdf = [0.3604888, 0.8167330, 0.9597484]
    correct_pdf = [0.12194724, 0.08343282, 0.05567275, 0.03610412]
    correct_lmom = [3.23636364, 1.14181818, 0.31272727, 0.14050066, 0.07817741]
    correct_nlogl = 20.549269


class TestWei(DistributionTestCase):
    dist = "wei"
    paras = {"loc": 0.6740393, "scale": 2.7087887, "c": 1.1750218}
    correct_fit = [0.6740393, 2.7087887, 1.1750218]
    correct_qua = [1.429808, 2.656981, 4.735337]
    correct_lmr = [3.2363636, 1.1418182, 0.2738853, 0.1413359]
    correct_cdf = [0.3507727, 0.8233116, 0.9600031]
    # This appears to be incorrect
    # correct_pdf = [0.07149587, 0.04550752, 0.02836919, 0.01738135]
    # New values taken from R, using `dweibull(x-0.6740393, shape=1.1750218, scale=2.7087887)`
    correct_pdf = [0.12592833, 0.08318826, 0.05339457, 0.03351231]
    correct_lmom = [3.2363636, 1.1418182, 0.31272723, 0.16137985, -0.09159867]
    correct_nlogl = 20.749053
