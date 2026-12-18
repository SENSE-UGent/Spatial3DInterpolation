#!/usr/bin/env python
r"""
This code is adapted from the original 'clhs_py' code (version 1.0.1) of Erika Wagoner,
available at https://github.com/wagoner47/clhs_py under the MIT licence.
Changes by Pablo De Weerdt, for the correct inclusion of categorical and integer
predictors and general debugging:
    - clhs_objective_func: also returns the objective per sample; the correlation
      objective uses all numeric predictors (continuous and integer)
    - categorical_objective_func: keeps the sign per sample, so that samples of
      under-represented classes are not selected for removal
    - resample_worst, resample: replace the worst sample based on the objective of
      all predictors (not only the continuous ones), breaking ties at random
    - clhs: automatic weights (weights='auto'), stopping criteria (stopping_window,
      stopping_tol) and optional tracking and plotting of the objective history
    - removed: counts_matrix and continuous_objective_func (now part of
      clhs_objective_func)
The other functions are based on the original code.

If you use the CLHS functionality, also cite: De Weerdt, P., Luca, S., Lin, L.,
and Van De Vijver, E. (submitted), "Conditioned Subsampling of Legacy Boreholes for
Subsurface Model Validation," submitted to Geoscientific Model Development.


---ORIGINAL TEXT---
Conditioned Latin Hypercube Sampling

This is a python implementation of the conditions LHS of Minasny & McBratney
(2006; C&G 32 1378).

I've also drawn heavily from the clhs R package of Roudier, Brugnard, Beaudette,
and Louis (CRAN entry: https://CRAN.R-project.org/package=clhs; github:
https://github.com/cran/clhs), but did not implement the cost option of their
code, nor the DLHS option of Minasny & McBratney (2010)


---LICENSE TEXT from 'clhs_py' code of Erika Wagoner---
MIT License

Copyright (c) 2019 Erika Wagoner and contributors

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
"""
import numpy as np
import pandas as pd
import warnings

__all__ = ["get_strata", "get_correlation_matrix", "get_random_samples",
           "categorical_objective_func", "correlation_objective_func",
           "clhs_objective_func", "resample_random", "resample_worst",
           "resample", "clhs"]
__author__ = "Erika Wagoner"
__copyright__ = "Copyright 2019, Erika Wagoner"
__credits__ = ["Erika Wagoner", "Zhonghua Zheng"]
__license__ = "MIT"
__version__ = "1.0.1"
__maintainer__ = "Erika Wagoner"
__email__ = "wagoner47+clhs@email.arizona.edu"
__status__ = "Development"


def get_strata(predictors, num_samples, good_mask=None):
    r"""Get sampling strata

    Get the quantiles of ``predictors`` as the sampling strata. This assumes
    that ``num_samples`` is already less than the number of (possibly masked)
    rows (the size along the 0th axis): this condition is not checked! The
    return is actually the ``num_samples + 1`` edges of the strata

    Parameters
    ----------
    predictors : array-like (Nrows,) or (Nrows, Npredictors)
        The input data to stratify, which may be 1D or 2D
    num_samples : ``int``
        The number of samples being drawn, which is the number of strata that
        will be created. Must be at least 1, but should be less than the
        number of rows in ``predictors``
    good_mask : array-like[`bool`] (Nrows,), optional
        A mask for selecting data, where `True` indicates good data and `False`
        indicates data to be excluded. If ``None`` (default), all data is
        assumed to be good

    Returns
    -------
    strata : :class:`numpy.ndarray`[``float``]
        The edges of the strata. If ``predictors`` is 1D, the result is also 1D
        with size ``num_samples + 1``. Otherwise, the shape is
        (``num_samples + 1``, Npredictors)

    Raises
    ------
    ValueError
        Raised if ``num_samples`` is less than 1
    """

    num_samples = int(num_samples)
    if good_mask is None:
        good_mask = np.ones(np.squeeze(predictors).shape[0], dtype=bool)
    if num_samples < 1:
        raise ValueError("Invalid number of samples: {}".format(num_samples))
    # Define the edges of the strata
    strata_edges = np.linspace(0, 1, num=(num_samples + 1))
    # For compatability with numpy versions before 1.15:
    if not hasattr(np, "quantile"):
        ## no quantile function, use percentile and multiply edges by 100
        strata_edges *= 100
        quantile_func = np.percentile
    else:
        ## use np.quantile
        quantile_func = np.quantile

    return quantile_func(
        np.squeeze(predictors)[good_mask], strata_edges, axis=0)


def get_correlation_matrix(predictors, good_mask=None):
    r"""Get the correlation matrix of the predictors

    This can handle 1D or 2D predictors

    Parameters
    ----------
    predictors : array-like (Nrows,) or (Nrows, Npredictors)
        The data for which to find the correlation matrix. 2D inputs should
        have columns (1st axis) corresponding to different predictors
    good_mask : array-like[`bool`] (Nrows,), optional
        A mask for selecting data, where `True` indicates good data and `False`
        indicates data to be excluded. If ``None`` (default), all data is
        assumed to be good

    Returns
    -------
    corr : ``float`` or :class:`numpy.ndarray`[``float``]
        The correlation matrix, which is a scalar when ``predictors`` is 1D or
        when it's length along the 1st axis is 1. The shape for the 2D case is
        (Npredictors, Npredictors)
    """
    if good_mask is None:
        good_mask = np.ones(np.squeeze(predictors).shape[0], dtype=bool)
    return np.corrcoef(np.squeeze(predictors)[good_mask], rowvar=False)


def get_random_samples(num_data, num_samples, good_mask=None, include=None):
    r"""Generate random sample of indices

    Randomly choose indices as the initialization for the cLHS. The optional
    parameter ``include`` gives an index or indices which must be in the
    selected indices

    Parameters
    ----------
    num_data : ``int``
        The number of rows (or observations) in the data
    num_samples : ``int``
        The number of samples to draw, which must be less than ``num_data``
    good_mask : array-like[`bool`] (Nrows,), optional
        A mask for selecting data, where `True` indicates good data and `False`
        indicates indices to be excluded. If ``None`` (default), all indices are
        assumed to be valid
    include : ``int`` or array-like[``int``], optional
        Indices that must be included in the sample, if any

    Returns
    -------
    sampled_indices : :class:`numpy.ndarray`[``int``] (``num_samples``,)
        The indices included in the random sampling
    remaining_indices : :class:`numpy.ndarray`[``int``]
        The indices not in the sampling, which will never contain any indices
        from ``include`` (if given). This will be 1D with length
        ``num_data - num_samples`` if all indices are valid, or
        ``num_data - num_samples - np.count_nonzero(~good_mask)``
        if any indices are masked out

    Raises
    ------
    ValueError
        Raised if ``include`` is not ``None`` and ``num_samples`` is not
        larger than ``include``
    """
    if good_mask is None:
        good_mask = np.ones(num_data, dtype=bool)
    masked_indices = np.arange(num_data, dtype=int)[good_mask]
    if include is None:
        include = []
    else:
        if num_samples <= np.size(include):
            raise ValueError("num_samples must be larger than the number of"
                             " indices that must be included")
    always_include_ = np.unique(include).astype(int)
    num_always_include = always_include_.size
    select_size = num_samples - num_always_include
    available_indices = masked_indices[np.isin(
        masked_indices, always_include_, invert=True, assume_unique=True)]
    sampled_indices = np.append(
        np.random.choice(available_indices, select_size, replace=False),
        always_include_)
    remaining_indices = masked_indices[np.isin(
        masked_indices, sampled_indices, invert=True, assume_unique=True)]
    return sampled_indices, remaining_indices


def categorical_objective_func(x_categorical, kappa):
    r"""Calculate the objective function for categorical predictors

    Parameters
    ----------
    x_categorical : :class:`pandas.DataFrame` (Nx, Ncategorical)
        The sampled categorical predictors, with observations as rows and
        predictors as columns
    kappa : dict[any, :class:`pandas.Series`[``float``]]
        The proportions of each unique category in the full data with
        Ncategorical key-value pairs. The keys can be anything to index the
        categorical predictors, but the values are the normalized counts of the
        unique values of each predictor.

    Returns
    -------
    o_categorical : ``float``
        The contribution to the objective function from the categorical
        predictors
    o_categorical_sample_wise : :class:`numpy.ndarray`[``float``] (Nx,)
        The signed contribution of each sample: the over- (positive) or
        under-representation (negative) of its class, summed over predictors.
        Used to select the worst sample in :func:`~.resample_worst`

    Notes
    -----
    The objective function for the categorical variables is defined in Minasny &
    McBratney (2006) [1]_ for :math:`n` samples and :math:`c` classes as

    .. math::

        O_2 = \sum_{j = 1}^c \left\lvert \frac{\eta\left(x_j\right)}{n}
              - \kappa_j \right\rvert\: ,

    where :math:`\eta\left(x_j\right)` is the number of samples :math:`x` in
    class :math:`j` and :math:`\kappa_j` is the proportion of class :math:`j` in
    the full (unsampled) data. Here, 'class' is used in a 1D sense. With
    multiple categorical predictors, I'm adding a sum over predictors.

    References
    ----------
    .. [1] B. Minasny, A. B. McBratney, "A conditioned Latin hypercube method
       for sampling in the presence of ancillary information", Computers &
       Geosciences, vol. 32, pp. 1378-1388, 2006.
    """
    obj_cat_total = 0.0
    n_samples = len(x_categorical)
    sample_wise_cat_obj = np.zeros(n_samples)

    for column in x_categorical.columns:
        vals = x_categorical[column].to_numpy()
        kappaj = kappa[column]

        unique_vals, counts = np.unique(vals, return_counts=True)
        sample_proportions = counts / n_samples

        diff_dict = {}
        for val, prop in zip(unique_vals, sample_proportions):
            # Positive means over-represented in sample
            diff_dict[val] = prop - kappaj.get(val, 0.0)

        for val, pop_prop in kappaj.items():
            if val not in diff_dict:
                diff_dict[val] = -pop_prop

        # The global objective O_2 must be the absolute sum
        obj_cat_total += sum(abs(v) for v in diff_dict.values())

        # Keep the sign per sample, so that samples of under-represented
        # classes are not selected for removal
        sample_diffs = np.array([diff_dict.get(v, 0.0) for v in vals])
        sample_wise_cat_obj += sample_diffs

    return obj_cat_total, sample_wise_cat_obj


def correlation_objective_func(x, data_corr):
    r"""Objective function contribution of the correlation matrix

    Calculate the objective function for the correlation matrix of the
    continuous variables

    Parameters
    ----------
    x : :class:`numpy.ndarray`[``float``] (Nx,) or (Nx, Ncontinuous)
        The sampled continuous predictors
    data_corr : ``float`` or :class:`numpy.ndarray`[``float``]
        The correlation matrix (or scalar) of the full (not sampled)
        continuous predictors. If 2D, must have shape (Ncontinuous, Ncontinuous)

    Returns
    -------
    o_corr : ``float``
        The contribution to the objective function from the correlation of the
        continuous predictors

    Notes
    -----
    The objective function for the correlation matrix is defined in Minasny &
    McBratney (2006) [1]_ for :math:`k` predictors as

    .. math::

        O_3 = \sum_{i = 1}^k \sum_{j = 1}^k \left\lvert C_{ij} - T_{ij}
        \right\rvert\: ,

    where :math:`C_{ij}` is the element in the :math:`i`'th row and :math:`j`'th
    column of the correlation matrix of the full predictors, and :math:`T_{ij}`
    is the same for the correlation matrix of the sampled predictors.

    References
    ----------
    .. [1] B. Minasny, A. B. McBratney, "A conditioned Latin hypercube method
       for sampling in the presence of ancillary information", Computers &
       Geosciences, vol. 32, pp. 1378-1388, 2006.
    """
    x_corr = get_correlation_matrix(x)
    return np.sum(np.abs(data_corr - x_corr))


def clhs_objective_func(x_continuous, x_categorical, x_numeric, quantiles, kappa,
                        data_corr, weights=None):
    r"""Calculate the weighted cLHS objective function

    Parameters
    ----------
    x_continuous : array-like (Nx,) or (Nx, Ncontinuous), or ``None``
        The sampled continuous predictors
    x_categorical : :class:`pandas.DataFrame` (Nx, Ncategorical), or ``None``
        The sampled categorical predictors
    x_numeric : array-like (Nx, Nnumeric), or ``None``
        The sampled numeric (float and integer) predictors, used for the
        correlation objective
    quantiles : :class:`numpy.ndarray`[``float``]
        The strata edges of the continuous predictors, see :func:`~.get_strata`
    kappa : dict
        The class proportions of the categorical predictors in the full data,
        see :func:`~.categorical_objective_func`
    data_corr : :class:`numpy.ndarray`[``float``] or ``None``
        The correlation matrix of the full numeric predictors
    weights : array-like[``float``] (3,), optional
        The weights of the continuous, categorical and correlation objectives.
        If ``None`` (default), all weights are 1

    Returns
    -------
    obj_tot : ``float``
        The total weighted objective
    obj_sample_wise : :class:`numpy.ndarray`[``float``] (Nx,)
        The weighted contribution of each sample to the continuous and
        categorical objectives, used by :func:`~.resample_worst`
    obj_categorical : ``float``
        The unweighted categorical objective
    obj_corr : ``float``
        The unweighted correlation objective
    """
    if weights is not None:
        weights_ = np.asarray(weights)
    else:
        weights_ = np.ones(3)

    n_samples = len(x_continuous) if x_continuous is not None else len(x_categorical)
    obj_sample_wise = np.zeros(n_samples)

    # 1. Continuous Objective
    if x_continuous is not None and np.size(x_continuous) > 0:
        x_cont_arr = np.asarray(x_continuous)
        q_arr = np.asarray(quantiles)

        # Reshape both arrays to 2D for the single-predictor case
        if x_cont_arr.ndim == 1:
            x_cont_arr = x_cont_arr.reshape(-1, 1)
        if q_arr.ndim == 1:
            q_arr = q_arr.reshape(-1, 1)

        sample_wise_cont = np.zeros(n_samples)
        obj_cont_total = 0.0

        for dim in range(x_cont_arr.shape[1]):
            strata_indices = np.digitize(x_cont_arr[:, dim], q_arr[:, dim]) - 1
            strata_indices = np.clip(strata_indices, 0, n_samples - 1)

            # Number of samples per stratum, ideally 1
            counts = np.bincount(strata_indices, minlength=n_samples)
            penalty = np.abs(counts - 1)

            obj_cont_total += np.sum(penalty)
            sample_wise_cont += penalty[strata_indices]

        obj_sample_wise += weights_[0] * sample_wise_cont
    else:
        obj_cont_total = 0

    # 2. Categorical Objective
    if x_categorical is not None and np.size(x_categorical) > 0:
        obj_categorical, obj_cat_sample_wise = categorical_objective_func(x_categorical, kappa)
        obj_sample_wise += weights_[1] * obj_cat_sample_wise
    else:
        obj_categorical = 0

    # 3. Correlation Objective (all numeric predictors)
    if x_numeric is not None and data_corr is not None:
        obj_corr = correlation_objective_func(x_numeric, data_corr)
    else:
        obj_corr = 0

    # Total weighted objective
    obj_all = np.array([obj_cont_total, obj_categorical, obj_corr])
    obj_tot = np.sum(weights_ * obj_all)

    return obj_tot, obj_sample_wise, obj_categorical, obj_corr


def resample_random(sampled_indices, remaining_indices, include=None):
    r"""Do random replacement of one item in the sample, but don't remove any
    indices in ``include``

    Parameters
    ----------
    sampled_indices : :class:`numpy.ndarray`[``int``] (Nsamp,)
        The indices of the previously selected sampling
    remaining_indices : :class:`numpy.ndarray`[``int``] (Nrem,)
        The indices which were not sampled (and which were not masked out),
        which should not have any indices from ``include`` (if given)
    include : ``int`` or array-like[``int``]
        Indices that must be in the sample, if any

    Returns
    -------
    new_sampled_indices : :class:`numpy.ndarray`[``int``] (Nsamp,)
        The indices of the new sampling
    new_remaining_indices : :class:`numpy.ndarray`[``int``] (Nrem,)
        The remaining indices not in the new sample (and not masked out). These
        won't contain anything from ``include`` (if given) as long as
        ``remaining_indices`` did not contain anything from ``include``
    """
    new_remaining_indices = remaining_indices.copy()
    new_sampled_indices = sampled_indices.copy()
    if include is None:
        include = np.array([], dtype=int)
    include_ = np.unique(include)
    idx_not_included = np.arange(new_sampled_indices.size)[
        np.isin(new_sampled_indices, include_, assume_unique=True, invert=True)]
    idx_removed = np.random.choice(idx_not_included)
    idx_added = np.random.choice(new_remaining_indices.size)
    index_to_remove = new_sampled_indices[idx_removed]
    index_to_sample = new_remaining_indices[idx_added]
    new_sampled_indices[idx_removed] = index_to_sample
    new_remaining_indices[idx_added] = index_to_remove
    return new_sampled_indices, new_remaining_indices


def resample_worst(obj_sample_wise, sampled_indices, remaining_indices, include=None):
    r"""Replace the worst sample by a random remaining index

    The sample with the highest contribution in ``obj_sample_wise`` is
    replaced by a randomly chosen index from ``remaining_indices``. Ties are
    broken at random, and indices in ``include`` are never removed

    Parameters
    ----------
    obj_sample_wise : :class:`numpy.ndarray`[``float``] (Nsamp,)
        The contribution of each sample to the objective function, as returned
        by :func:`~.clhs_objective_func`
    sampled_indices, remaining_indices, include
        See :func:`~.resample_random`

    Returns
    -------
    new_sampled_indices, new_remaining_indices : :class:`numpy.ndarray`[``int``]
        See :func:`~.resample_random`
    """
    new_remaining_indices = remaining_indices.copy()
    new_sampled_indices = sampled_indices.copy()

    if include is None:
        include = np.array([], dtype=int)
    include_ = np.unique(include)

    removable_mask = np.isin(new_sampled_indices, include_, assume_unique=True, invert=True)
    removable_positions = np.arange(new_sampled_indices.size)[removable_mask]

    if removable_positions.size == 0:
        return new_sampled_indices, new_remaining_indices

    # Find the worst removable sample(s)
    removable_penalties = obj_sample_wise[removable_positions]
    max_penalty = np.max(removable_penalties)

    worst_candidates = removable_positions[removable_penalties == max_penalty]

    # Break ties randomly among worst candidates
    idx_removed = np.random.choice(worst_candidates)
    idx_added = np.random.choice(new_remaining_indices.size)

    index_to_remove = new_sampled_indices[idx_removed]
    index_to_sample = new_remaining_indices[idx_added]

    new_sampled_indices[idx_removed] = index_to_sample
    new_remaining_indices[idx_added] = index_to_remove

    return new_sampled_indices, new_remaining_indices


def resample(p, sampled_indices, remaining_indices, obj_sample_wise, include=None):
    r"""Resample at random with probability ``p``, otherwise replace the worst
    sample (see :func:`~.resample_random` and :func:`~.resample_worst`)
    """
    if not 0 < p < 1:
        raise ValueError("p should be between 0 and 1 (exclusive)")
    r = np.random.rand()

    if r < p:
        return resample_random(sampled_indices, remaining_indices, include)
    else:
        return resample_worst(obj_sample_wise, sampled_indices, remaining_indices, include)


def clhs(predictors, num_samples, good_mask=None, include=None,
         max_iterations=10000, objective_func_limit=None, stopping_window=None,
         initial_temp=1, temp_decrease=0.95, cycle_length=10, p=0.5,
         weights=None, progress=True, random_state=None,
         track_history=True, plot_history=False, stopping_tol=None,
         **progress_kwargs):
    r"""Generate conditioned Latin Hypercube sampling

    The full conditioned Latin Hypercube sampler. A progress bar may optionally
    be displayed, but may not be informative for large maximum number of
    iterations when a stopping criterion is given.

    Parameters
    ----------
    predictors : array-like (Nx,) or (Nx, Npredictors)
        The full set of predictors (independent data) with rows corresponding
        to observations and columns (if any) to individual predictors
    num_samples : ``int``
        The number of samples to draw. Must be less than the number of rows
        in ``predictors``
    good_mask : array-like[`bool`] (Nx,), optional
        A mask for selecting data, where `True` indicates good data and `False`
        indicates data to be excluded. If ``None`` (default), all data is
        assumed to be good
    include : ``int`` or array-like[``int``], optional
        Indices that must be included in the sample, if any
    max_iterations : ``int``, optional
        The maximum number of iterations, with a warning issued if
        convergence is not reached (based on the stopping criterion) within
        this number of iterations. Default 10,000
    objective_func_limit : ``float``, optional
        Absolute stopping criterion, if any. The code stops as soon as the
        total (weighted) objective of the accepted sample falls to or below
        this value. If ``None`` (default), this criterion is not used
    stopping_window : ``int``, optional
        Number of most recent iterations used for the convergence criterion,
        at least 2. Must be given together with ``stopping_tol``. Default
        ``None``
    stopping_tol : ``float``, optional
        Convergence criterion: the code stops when, over the last
        ``stopping_window`` iterations, the difference between the highest and
        lowest accepted objective is smaller than this value. Must be given
        together with ``stopping_window``. Default ``None``. If neither this
        nor ``objective_func_limit`` is given, the code runs for
        ``max_iterations``
    initial_temp : ``float``, optional
        The starting temperature for simulated annealing. This must be in the
        range (0, 1]. Default 1
    temp_decrease : ``float``, optional
        The cooling factor, so that the temperature after cooling is this
        number times the temperature before cooling. Must be in the range (0,
        1). Default 0.95
    cycle_length : ``int``, optional
        The number of iterations between cooling steps for the simulated
        annealing. Default 10
    p : ``float``, optional
        The probability of doing a random resample rather resampling from the
        worst stratum when performing changes. Must be in the range (0, 1).
        Default 0.5
    weights : array-like[``float``] (3,), optional
        The weights for the objective function components. See
        :func:`~.clhs_objective_func`. If ``None`` (default), uses a weight of
        1 for all components. With ``'auto'``, the weights are set so that the
        weighted objectives of the initial sample sum to 3, shared according to
        the proportions of continuous, categorical and numeric predictors
    progress : `bool`, optional
        If `True` (default), display a progress bar and other progress
        information
    random_state : ``int`` or tuple, optional
        A random state to initialize (or a seed for integer input). Not
        setting this may cause irreproducible results. See the documentation
        for :func:`numpy.random.set_state` for requirements on tuple input.
        Default ``None``
    track_history : `bool`, optional
        If `True` (default), return the accepted objective of every iteration
        as ``obj_history`` in the results
    plot_history : `bool`, optional
        If `True`, plot the objective and its components over the iterations
        (requires matplotlib). Default `False`
    **progress_kwargs
        Keyword arguments for the progress bar, only if ``progress`` is
        ``True``. See documentation for :class:`tqdm.tqdm` for details.

    Returns
    -------
    results : ``dict``
        A dictionary containing the results after the stopping criterion or
        after ``max_iterations`` steps. The contents of the dictionary are
        described in *Notes* below

    Raises
    ------
    ValueError
        Raised if ``num_samples`` is longer than the number of rows in
        ``predictors``, if ``temp_decrease`` is not in (0, 1),
        if ``initial_temp`` is not in (0, 1], if ``p`` is not in (0, 1), or if
        ``include`` is not ``None`` and ``num_samples`` is not larger than the
        length of ``include``, or if only one of ``stopping_window`` and
        ``stopping_tol`` is given
    UserWarning
        Raise if ``max_iterations`` reached without convergence

    See also
    --------
    tqdm.tqdm, tqdm.trange : Progress bar

    Notes
    -----
    The ``results`` dictionary keys are all strings. The values for each key
    are, with types in parentheses:

    - sample_indices (:class:`numpy.ndarray`[``int``] of size ``num_samples``):

      The indices of the full data that are 'good' (if a mask was given) and
      are in the final LH sampling
    - remaining_indices (:class:`numpy.ndarray`[``int``] of size
      ``numpy.count_nonzero(good_mask) - num_samples``):

      The indices of the full data that are 'good' (if a mask was given) but are
      not in the LH sampling
    - obj (``float``):

      The final value of the full objective function
    - obj_sample_wise (:class:`numpy.ndarray`[``float``] of size
      ``num_samples``):

      The contribution of each sample to the weighted objective function, as
      output from :func:`~.clhs_objective_func`
    - x (:class:`pandas.DataFrame`):

      The predictors at the final sampled indices
    - r (:class:`pandas.DataFrame`):

      The non-sampled predictors that are not masked (if a mask was given)
    - iterations (``int``):

      The number of iterations performed
    - obj_history (:class:`numpy.ndarray`[``float``]):

      The accepted objective before the first and after every iteration. Only
      included if ``track_history``, ``plot_history`` or ``stopping_window``
      is set
    """
    if (stopping_window is None) != (stopping_tol is None):
        raise ValueError("stopping_window and stopping_tol must be given "
                         "together (or both left as None)")

    if stopping_window is not None and int(stopping_window) < 2:
        raise ValueError("stopping_window must be at least 2")

    if random_state is not None:
        if isinstance(random_state, int):
            np.random.seed(random_state)
        else:
            np.random.set_state(random_state)
    if progress:
        # Add some keyword arguments for the progress bar if not included
        progress_kwargs["desc"] = progress_kwargs.get("desc", "cLHS")
        progress_kwargs["dynamic_ncols"] = progress_kwargs.get(
            "dynamic_ncols", True)
        progress_kwargs["bar_format"] = progress_kwargs.get(
            "bar_format", "{desc}:{percentage:3.0f}%|{bar}|{n_fmt}/{total_fmt}"
            " [Elapsed time: {elapsed_s}, ETA: {remaining_s}, {rate_fmt}"
            "{postfix}]")
    predictors_df = pd.DataFrame(data=np.squeeze(predictors))
    n_rows = len(predictors_df.index)
    if good_mask is None:
        good_mask = np.ones(n_rows, dtype=bool)

    n_obs = len(predictors_df[good_mask].index)
    n_included = np.size(include) if include is not None else 0
    samples_needed = num_samples - n_included

    if samples_needed >= n_obs:
        raise ValueError("Too many samples requested ({}) for predictors with"
                         " {} observations".format(samples_needed, n_obs))
    if include is not None and num_samples <= np.size(include):
        raise ValueError("num_samples must be larger than the number of indices"
                         " that must be included")

    # Find categorical columns vs continuous columns
    continuous_predictors = predictors_df.select_dtypes(
        include=["float32","float64",float])
    categorical_predictors = predictors_df.select_dtypes(
        exclude=["float32","float64",float])

    # Check the annealing settings
    if not 0 < temp_decrease < 1:
        raise ValueError("temp_decrease should be between 0 and 1 (exclusive)")
    if not 0 < initial_temp <= 1:
        raise ValueError("initial_temp should be greater than 0 and no larger than 1")
    if not 0 < p < 1:
        raise ValueError("p should be between 0 and 1 (exclusive)")

    # Select ALL numeric columns for the correlation matrix (floats + ints)
    numeric_predictors = predictors_df.select_dtypes(include=np.number)

    n_categorical = len(categorical_predictors.columns)
    n_continuous = len(continuous_predictors.columns)
    n_numeric = len(numeric_predictors.columns)

    if n_continuous > 0:
        quantiles = get_strata(continuous_predictors, num_samples, good_mask)
    else:
        quantiles = None

    # Correlation matrix of all numeric predictors (floats and integers)
    if n_numeric > 1:
        data_corr = get_correlation_matrix(numeric_predictors, good_mask)
    else:
        data_corr = None

    if n_categorical > 0:
        ## Get the proportion of each category (for objective function)
        categorical_proportions = dict(
            (column, categorical_predictors[column][good_mask].value_counts(
                normalize=True)) for column in categorical_predictors.columns)
    else:
        categorical_proportions = None

    # Use numpy arrays for fast indexing inside the loop
    cont_pred_arr = continuous_predictors.to_numpy() if n_continuous > 0 else None
    cat_pred_arr = categorical_predictors.copy() if n_categorical > 0 else None
    num_pred_arr = numeric_predictors.to_numpy() if n_numeric > 1 else None

    sample_indices, remaining_indices = get_random_samples(
        n_rows, num_samples, good_mask, include)

    x_continuous = cont_pred_arr[sample_indices] if n_continuous > 0 else None
    x_categorical = cat_pred_arr.iloc[sample_indices] if n_categorical > 0 else None
    x_numeric = num_pred_arr[sample_indices] if num_pred_arr is not None else None

    # Total unique features being sampled
    n_total = n_continuous + n_categorical

    if isinstance(weights, str) and weights.lower() == 'auto':

        raw_obj, _, raw_cat, raw_corr = clhs_objective_func(
            x_continuous, x_categorical, x_numeric, quantiles, categorical_proportions, data_corr, None)

        raw_cont = raw_obj - raw_cat - raw_corr

        if n_total > 0:
            # Proportions of feature types
            p_cont = n_continuous / n_total
            p_cat = n_categorical / n_total
            p_num = n_numeric / n_total

            # Distributions get a base weight of 1, Correlation gets a weight based on numeric proportion
            total_shares = 1.0 + p_num

            # Apportion the total budget of 3.0 based on shares
            dist_target = 3.0 * (1.0 / total_shares)
            target_corr = 3.0 * (p_num / total_shares)

            # Split the distribution budget proportionally between continuous and categorical
            target_cont = dist_target * p_cont
            target_cat = dist_target * p_cat
        else:
            # Fallback if no features are provided
            target_cont = target_cat = target_corr = 1.0

        # Calculate actual weights to hit the normalized targets
        w1 = target_cont / raw_cont if raw_cont > 0 else 0.0
        w2 = target_cat / raw_cat if raw_cat > 0 else 0.0
        w3 = target_corr / raw_corr if raw_corr > 0 else 0.0

        actual_weights = [w1, w2, w3]

        obj, obj_sample_wise, obj_categorical, obj_corr = clhs_objective_func(
            x_continuous, x_categorical, x_numeric, quantiles, categorical_proportions,
            data_corr, actual_weights)

    else:
        actual_weights = weights if weights is not None else [1.0, 1.0, 1.0]
        obj, obj_sample_wise, obj_categorical, obj_corr = clhs_objective_func(
            x_continuous, x_categorical, x_numeric, quantiles, categorical_proportions, data_corr, actual_weights)

    temp = initial_temp

    # The main loop uses the numeric weights (also for weights='auto')
    weights = actual_weights

    # Accepted state
    current_sample_indices = sample_indices.copy()
    current_remaining_indices = remaining_indices.copy()
    current_obj = obj
    current_obj_sample_wise = obj_sample_wise.copy()
    current_obj_categorical = obj_categorical
    current_obj_corr = obj_corr

    obj_history = []
    obj_cat_history = []
    obj_cont_history = []
    obj_corr_history = []

    keep_history = track_history or plot_history or stopping_window is not None
    if keep_history:
        obj_history.append(current_obj)
        weighted_cat = current_obj_categorical * actual_weights[1]
        weighted_corr = current_obj_corr * actual_weights[2]
        weighted_cont = current_obj - weighted_cat - weighted_corr

        obj_cont_history.append(weighted_cont)
        obj_cat_history.append(weighted_cat)
        obj_corr_history.append(weighted_corr)

    def range_func(show_progress, num, **kwargs):
        if show_progress:
            import tqdm
            return tqdm.trange(num, **kwargs)
        else:
            return range(num)

    iterator = range_func(progress, max_iterations, **progress_kwargs)
    last_index_reached = 0

    converged = False

    for i in iterator:
        last_index_reached = i

        sample_indices, remaining_indices = resample(
            p, current_sample_indices,
            current_remaining_indices,
            current_obj_sample_wise,
            include)

        x_continuous = cont_pred_arr[sample_indices] if n_continuous > 0 else None
        x_categorical = cat_pred_arr.iloc[sample_indices] if n_categorical > 0 else None
        x_numeric = num_pred_arr[sample_indices] if num_pred_arr is not None else None

        obj, obj_sample_wise, obj_categorical, obj_corr = clhs_objective_func(
            x_continuous, x_categorical, x_numeric, quantiles, categorical_proportions,
            data_corr, weights)

        delta_obj = obj - current_obj

        if delta_obj <= 0 or np.random.rand() < np.exp(-delta_obj / temp):
            current_sample_indices = sample_indices.copy()
            current_remaining_indices = remaining_indices.copy()
            current_obj = obj
            current_obj_sample_wise = obj_sample_wise.copy()
            current_obj_categorical = obj_categorical
            current_obj_corr = obj_corr

        if keep_history:
            # Record the accepted state
            obj_history.append(current_obj)
            weighted_cat = current_obj_categorical * actual_weights[1]
            weighted_corr = current_obj_corr * actual_weights[2]
            weighted_cont = current_obj - weighted_cat - weighted_corr

            obj_cont_history.append(weighted_cont)
            obj_cat_history.append(weighted_cat)
            obj_corr_history.append(weighted_corr)

        if i % cycle_length == 0:
            temp *= temp_decrease

        # Stopping criteria, evaluated on the accepted state
        if objective_func_limit is not None and current_obj <= objective_func_limit:
            converged = True
            break
        if stopping_window is not None and len(obj_history) >= stopping_window:
            recent_history = obj_history[-int(stopping_window):]
            if (max(recent_history) - min(recent_history)) < stopping_tol:
                converged = True
                break

    if progress:
        iterator.close()

    if (objective_func_limit is not None or stopping_window is not None) and not converged:
        warnings.warn("Did not reach the stopping criterion (objective_func_limit={}, "
                      "stopping_window={}, stopping_tol={}) within {} iterations".format(
                          objective_func_limit, stopping_window, stopping_tol, max_iterations))

    # Build the result only once, at the end
    current_results = dict(
        sample_indices=current_sample_indices,
        remaining_indices=current_remaining_indices,
        x=predictors_df.iloc[current_sample_indices].copy(),
        r=predictors_df.iloc[current_remaining_indices].copy(),
        obj=current_obj,
        obj_sample_wise=current_obj_sample_wise,
        iterations=last_index_reached + 1
    )

    if keep_history:
        current_results["obj_history"] = np.array(obj_history)

    if plot_history:
        try:
            import matplotlib.pyplot as plt
            plt.figure(figsize=(10, 6))
            plt.plot(obj_history, label='Total Objective (O)', color='blue', linewidth=1.5)
            plt.plot(obj_cont_history, label='Cont Objective (O1)', color='green', linewidth=0.5)
            plt.plot(obj_cat_history, label='Cat Objective (O2)', color='purple', linewidth=0.5)
            plt.plot(obj_corr_history, label='Corr Objective (O3)', color='brown', linewidth=0.5)

            plt.axhline(y=np.min(obj_history), color='black', linestyle='--', label=f'Min O: {np.min(obj_history):.4f}')
            plt.xlabel('Iteration')
            plt.ylabel('Objective Function Value (O)')
            plt.title('cLHS Optimization Trajectory')
            plt.grid(True, linestyle=':', alpha=0.7)
            plt.legend()
            plt.tight_layout()
            plt.show()
        except ImportError:
            warnings.warn("matplotlib is required to plot the optimization history.")
    return current_results
