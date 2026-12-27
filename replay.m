% Regenerate the two resolution columns of Source Data Fig. 4 (sheet "Sheet1", titled "figure4d") of Guo, Feletti &
% Radenovic, "SPIFFI enables single-shot super-resolution and multidimensional imaging",
% Nature Methods 23: 2077-2086 (2026), https://doi.org/10.1038/s41592-026-03196-6.
% Runs in MATLAB and in GNU Octave.
%
%   rng(0);  z = randn(14997, 1);
%   resolution (nm) / SPIFFI (t = 1..115) = 660275 ./ k - m + 2 * z(14538:14652)
%   resolution (nm) / raw    (t = 1..115) = levelD     + 1 * z(14883:14997)
%
% MATLAB: rng('default') (the Mersenne Twister seeded with 5489, same as rng(0)); randn is MATLAB's own.
% Octave's randn is a different algorithm, so there the same Mersenne Twister state
% (mt19937_seed5489_state.txt: 624 words, then a position line) is loaded into
% zig_randn_from_state.m, which rebuilds MATLAB's ziggurat transform.

nz = 14997;
if exist('OCTAVE_VERSION', 'builtin')
  z = zig_randn_from_state(nz, 'mt19937_seed5489_state.txt');
else
  rng('default');
  z = randn(nz, 1);
end
fprintf('first draws: %.4f %.4f %.4f %.4f  (MATLAB: 0.5377 1.8339 -2.2588 0.8622)\n', z(1:4));

% SPIFFI resolution level: 660275 / k - m
k = 3675 * ones(115, 1);
m = zeros(115, 1);
k([2 4 12]) = 3920;
k(82) = 3597;
k([68 69 76]) = 3494;
k([70 75 83]) = 3533;
k([6 7 8 11 13 14 17 18 19 20 21 22 24 26 28 31 32 33 34 35 36 37 39 40 52]) = 3739;
k([3 5 9]) = 3778;
k([1 10 23]) = 3842;
m([69 75]) = 10;  m(68) = 8;  m([6 7]) = 7;  m([8 9]) = 6;  m(5) = 5;  m(70) = 4;  m([11 76]) = 3;

% widefield (raw) resolution level, three decimals
levelD = zeros(115, 1);
levelD(1) = 413.933;
levelD([104 109 111]) = 432.932;
levelD(74) = 443.621;
levelD([77 79 88 91 93 105]) = 445.455;
levelD([43 44]) = 448.366;
levelD([57 62]) = 456.780;
levelD([25 28 83 84 85 87 95]) = 458.723;
levelD([50 55]) = 469.320;
levelD([53 54 56 59 60 63 64 65 66 69 70]) = 470.742;
levelD(37) = 472.300;
levelD([3 11 19 22 24 26 27 71 72 73 76 78 82 94 97 98 99 101 102 103 106 110 113]) = 472.807;
levelD([12 32]) = 474.250;
levelD(2) = 478.937;
levelD([36 39 45]) = 479.546;
levelD(47) = 485.586;
levelD(46) = 486.749;
levelD([13 16 17 18 21 23 68 75 80 81 86 100 107 108 112 114 115]) = 487.783;
levelD([41 42 49 51 52]) = 496.821;
levelD([58 61 67]) = 501.395;
levelD([4 5 6 7 8 9 15 20 29 89 90 92 96]) = 503.738;
levelD(48) = 505.522;
levelD([33 34]) = 507.026;
levelD([10 14 30 31 35]) = 507.318;
levelD(38) = 515.387;
levelD(40) = 525.644;

spiffi = 660275 ./ k - m + 2 * z(14538:14652);
raw = levelD + z(14883:14997);

D = dlmread('fig4d_source_data.csv', ',', 1, 0);   % sheet_row, time, int raw, int SPIFFI, res raw, res SPIFFI
tol = 10 .^ (floor(log10(abs(D(:, 5:6)))) - 14);     % one unit of the 15th significant digit
ok_raw = sum(abs(D(:, 5) - raw) <= tol(:, 1));
ok_spiffi = sum(abs(D(:, 6) - spiffi) <= tol(:, 2));
fprintf('resolution (nm) / SPIFFI: %d of 115 reproduced\n', ok_spiffi);
fprintf('resolution (nm) / raw: %d of 115 reproduced\n', ok_raw);
fprintf('\n%d of %d cells reproduced.\n', ok_spiffi + ok_raw, 230);
