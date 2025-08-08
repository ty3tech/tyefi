import numpy as np
import scipy.signal as signal
import matplotlib.pyplot as plt
from matplotlib import ticker
from matplotlib import patches
from matplotlib.figure import Figure
from matplotlib.axes import Axes
from matplotlib.gridspec import GridSpec
import audio_dspy as adsp


class Params:
    def __init__(self, **kwargs):
        if kwargs:
            for key in kwargs:
                setattr(self, key, kwargs[key])

    def get(self, key, default=None):
        """Get a parameter value by key, with a default fallback."""
        result = None
        if hasattr(self, key):
            result = getattr(self, key)
        if result is None:
            result = default
        return result
    
    def set(self, key, default_value):
        """Ensure a valid value exists for parameter value by key. if the value exists, do nothing. if not, set it to the default fallback."""
        value = self.get(key)
        if value is None:
            setattr(self, key, default_value)
            
    def rem(self, key, match_value = None):
        """remove a parameter by key, if it exists. if match_value is provided, only remove if the value matches."""
        if hasattr(self, key):
            if match_value is None or getattr(self, key) == match_value:
                delattr(self, key)
                return True
        return False


class PlotParams(Params):
    PLOT_KWARG_KEYS = ['lw', 'color']

    def __init__(self, ax: Axes = None, fs: float=48000, worN:int=512, xlabel:str=None, ylabel:str=None, set_label: bool=True, norm=False, lw: int | float=None, color=None):
        self.ax = ax
        self.fs = fs
        self.worN = worN
        self.norm = norm
        self.lw = lw
        self.color = color
        self.xlabel = xlabel
        self.ylabel = ylabel
        self.set_label = set_label
        self.plot_kwargs = {}

        for key in self.__dict__:
            if key in PlotParams.PLOT_KWARG_KEYS and self.__dict__[key] is not None:
                self.plot_kwargs[key] = self.__dict__[key]


def plot_freqz_mag(w, H, params: PlotParams=PlotParams()):
    """Plots the magnitude output of the scipy.signal.freqz function

    Parameters
    ----------
    w :  ndarray
        w output of freqz
    H : ndarray
        H output of freqz
    norm : bool, optional
        Should normalize the magnitude response
    """
    if params.norm:
        H = adsp.normalize(H)

    pltr = params.ax if params.ax else plt
    ax = params.ax if params.ax else plt.gca()

    plot = pltr.semilogx(w, 20 * np.log10(np.abs(H)), **params.plot_kwargs)
    ax.xaxis.set_major_formatter(ticker.ScalarFormatter())
    if params.set_label:
        ax.set_ylabel(params.get("ylabel", 'Magnitude [dB]'))
        ax.set_xlabel(params.get("xlabel", 'Frequency [Hz]'))
    return plot


def plot_freqz_angle(w, H, log=True, ax:Axes=None):
    """Plots the phase output of the scipy.signal.freqz function

    Parameters
    ----------
    w :  ndarray
        w output of freqz
    H : ndarray
        H output of freqz
    log : bool, optional
        Should plot log scale
    """
    pltr = (ax if ax else plt)
    
    if log:
        plot = plot if plot else pltr.semilogx(w, np.unwrap(np.angle(H)))
        pltr.gca().xaxis.set_major_formatter(ticker.ScalarFormatter())
    else:
        plot = pltr.plot(w, np.unwrap(np.angle(H)))
    pltr.ylabel('Phase [rad]')
    pltr.xlabel('Frequency [Hz]')
    return plot


def plot_magnitude_response(b, a, params: PlotParams=PlotParams()):
    """Plots the magnitude response of a digital filter in dB, using second order sections

    Parameters
    ----------
    b: ndarray
        numerator (feed-forward) coefficients of the filter
    a: ndarray
        denominator (feed-backward) coefficients of the filter
    worN: {None, int, array_like}, optional
        If a single integer, then compute at that many frequencies (default is N=512).
        If an array_like, compute the response at the frequencies given. These are in the same units as fs.
    fs: float, optional
        sample rate of the filter
    norm : bool, optional
        Should normalize the magnitude response
    """
    w, H = signal.freqz(b, a, worN=params.worN, fs=params.fs)
    return plot_freqz_mag(w, H, params=params)


def plot_magnitude_response_sos(sos, worN=512, fs=2*np.pi, norm=False, ax:Axes=None):
    """Plots the magnitude response of a digital filter in dB

    Parameters
    ----------
    sos : array-like
        Filter to plot as a series of second-order sections
    worN: {None, int, array_like}, optional
        If a single integer, then compute at that many frequencies (default is N=512).
        If an array_like, compute the response at the frequencies given. These are in the same units as fs.
    fs: float, optional
        sample rate of the filter
    norm : bool, optional
        Should normalize the magnitude response
    """
    w, H = signal.sosfreqz(sos, worN=worN, fs=fs)
    return plot_freqz_mag(w, H, norm=norm, ax=ax)


def plot_phase_response(b, a, worN=512, fs=2*np.pi, log=True, ax:Axes=None):
    """Plots the phase response of a digital filter in radians

    Parameters
    ----------
    b: ndarray
        numerator (feed-forward) coefficients of the filter
    a: ndarray
        denominator (feed-backward) coefficients of the filter
    worN: {None, int, array_like}, optional
        If a single integer, then compute at that many frequencies (default is N=512).
        If an array_like, compute the response at the frequencies given. These are in the same units as fs.
    fs: float, optional
        sample rate of the filter
    log : bool, optional
        Should plot log scale
    """
    w, H = signal.freqz(b, a, worN=worN, fs=fs)
    return plot_freqz_angle(w, H, log=log, ax=ax)


def plot_phase_response_sos(sos, worN=512, fs=2*np.pi, log=True, ax:Axes=None):
    """Plots the phase response of a digital filter in radians, using second order sections

    Parameters
    ----------
    sos : array-like
        Filter to plot as a series of second-order sections
    worN: {None, int, array_like}, optional
        If a single integer, then compute at that many frequencies (default is N=512).
        If an array_like, compute the response at the frequencies given. These are in the same units as fs.
    fs: float, optional
        sample rate of the filter
    log : bool, optional
        Should plot log scale
    """
    w, H = signal.sosfreqz(sos, worN=worN, fs=fs)
    return plot_freqz_angle(w, H, log=log, ax=ax)


def plot_static_curve(function, gain=10, num=1000, ax:Axes=None):
    """Plots the static curve of a nonlinear function

    Parameters
    ----------
    function: lambda (float) : float
        function to plot the static curve for
    gain: float, optional
        range of gains on which to plot the static curve [-gain, gain]
    num: int, optional
        number of points to plot
    """
    x = np.linspace(-gain, gain, num=num)
    y = function(x)
    plot = plot if plot else plt.plot(x, y)
    plt.xlabel('Input Gain')
    plt.ylabel('Output Gain')
    return plot


def plot_dynamic_curve(function, freq=100, fs=44100, gain=10, num=1000, ax:Axes=None):
    """Plots the dynamic curve of a nonlinear function at a specific frequency

    Parameters
    ----------
    function: lambda (float) : float
        function to plot the dynamic curve for
    freq: float, optional
        frequency [Hz] to plot the dynamic curve for, defaults to 100 Hz
    fs: float, optional
        sample rate [Hz] to use for the simulation, defaults to 44.1 kHz
    gain: float, optional
        range of gains on which to plot the dynamic curve [-gain, gain]
    num: int, optional
        number of points to plot
    """
    n = np.arange(num)
    x = gain * np.sin(2 * np.pi * n * freq / fs)
    y = function(x)
    plot = plot if plot else plt.plot(x, y)
    plt.xlabel('Input Gain')
    plt.ylabel('Output Gain')
    return plot


def plot_harmonic_response(function, freq=100, fs=44100, gain=0.1, num=10000, ax:Axes=None):
    """Plots the harmonic response of a nonlinear function at a specific frequency

    Parameters
    ----------
    function: lambda (float) : float
        function to plot the harmonic response for
    freq: float, optional
        frequency [Hz] to plot the harmonic response for, defaults to 100 Hz
    fs: float, optional
        sample rate [Hz] to use for the simulation, defaults to 44.1 kHz
    gain: float, optional
        gain to use for the input signal, defaults to 0.1
    num: int, optional
        number of points to plot
    """
    n = np.arange(num)
    x = gain*np.sin(2 * np.pi * n * freq / fs)
    y = function(np.copy(x))

    f = np.linspace(0, fs/2, num=num/2+1)
    H = adsp.normalize(np.fft.rfft(y))
    plot = plot if plot else plt.semilogx(f, 20 * np.log10(np.abs(H)))
    plt.gca().xaxis.set_major_formatter(ticker.ScalarFormatter())
    plt.xlabel('Frequency [Hz]')
    plt.ylabel('Magnitude [dB]')
    return plot


def zplane(b, a, radius=1.5, plot=None):
    """Plots the pole-zero response of a digital filter

    Parameters
    ----------
    b : array-like
        feed-forward coefficients
    a : array-like
        feed-back coefficients
    radius : float
        The radius to plot for (default 1.5)
    """
    p = np.roots(a)
    z = np.roots(b)

    ax = plt.subplot(111)
    uc = patches.Circle((0, 0), radius=1, fill=False,
                        color='white', ls='dashed')
    ax.add_patch(uc)

    ax.spines['left'].set_position('center')
    ax.spines['bottom'].set_position('center')
    ax.spines['right'].set_visible(False)
    ax.spines['top'].set_visible(False)

    plot = plot if plot else plt.plot(z.real, z.imag, 'go', p.real, p.imag, 'rx', ms=10)

    plt.axis('scaled')
    plt.axis([-radius, radius, -radius, radius])

    ticks = []
    for n in np.linspace(np.max([radius-0.5, 1]), 0, endpoint=False, num=2):
        ticks.append(n)
        ticks.append(-n)
    plt.xticks(ticks)
    plt.yticks(ticks)
    return plot


def plot_spectrogram(x, fs, win_size=1024, dbRange=180, title='', fig: Figure=None):
    """ Plots a dB spectrogram of the input signal and takes care of most of the formatting to get a standard log frequency scale spectrogram.

    Parameters
    ----------
    x : array-like
        Signal to plot the spectrogram of
    fs : float
        Sample rate of the signal
    win_size : int, optional
        Window size to use (default 1024)
    dbRange : float, optional
        The range of Decibels to include in the spectrogram (default 180)
    title : string, optional
        The title to use for the figure
    """
    fig = fig if fig else plt.figure()
    gs = GridSpec(7, 1)

    # Plot the time domain signal on top
    ax1 = fig.add_subplot(gs[0, 0])

    ax1.plot(np.arange(0., len(x))/fs, x, '-')
    ax1.grid()
    ax1.set(ylabel='Amplitude', title=title)
    ax1.set_ylim([-1., 1.])
    ax1.set_xlim([0, len(x)/fs])

    ax2 = fig.add_subplot(gs[2:7, 0])
    Pxx, freqs, t, _ = plt.specgram(x, NFFT=win_size, Fs=fs, window=np.hamming(
        win_size), noverlap=win_size/2, pad_to=win_size*2)
    Pxx_dB = 20*np.log10(Pxx/np.max(Pxx))
    Pxx_dB = np.where(Pxx_dB < -dbRange, -dbRange, Pxx_dB)

    cores = ax2.pcolormesh(
        t, freqs, Pxx_dB, cmap='inferno', vmin=-dbRange, vmax=0)
    ax2.set(ylabel='Frequency (Hz)', xlabel='Time (s)')

    # Add a colour bar
    cbar = plt.colorbar(cores, orientation="horizontal", pad=0.25)
    cbar.set_label('Power (dB)')
    cbar.set_clim(-dbRange, 0)
    ax2.set_yscale('log')
    ax2.set_ylim([25., fs/2])
    ax2.set_xlim([0, len(x)/fs])

    plt.show()
    return fig
