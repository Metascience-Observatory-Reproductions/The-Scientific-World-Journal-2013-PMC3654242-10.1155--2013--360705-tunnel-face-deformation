% Regenerate the 300 plotted values of Figure 10 of Lu et al. (2013), The Scientific World Journal,
% article 360705, from MATLAB's legacy normal generator randn('state', 0), and compare them with the
% points read from the PDF (extract_figure_points.py).
% MATLAB: runs the generator itself and checks it against matlab_v5_randn_seed0_draws.txt.
% GNU Octave has no MATLAB 5 generator, so there the draws are read from that file (exported from
% MATLAB R2026b with randn('state',0); randn(3300,1)). The recipe below is identical in both.

fileu = load('matlab_v5_randn_seed0_draws.txt');
if exist('OCTAVE_VERSION', 'builtin')
  z = fileu;
else
  randn('state', 0);
  z = randn(3300, 1);
  if max(abs(z - fileu)) > 0, error('generator differs from matlab_v5_randn_seed0_draws.txt'); end
end
z = z(3001:3300);                      % point i uses the draw at 0-based position 3000 + i - 1

m = [repmat(-15, 50, 1); repmat(-10, 15, 1); repmat(-10, 35, 1); repmat(-7, 100, 1); repmat(-3, 100, 1)];
s = [repmat(15, 50, 1);  repmat(10, 15, 1);  repmat(5, 35, 1);   repmat(5, 100, 1);  repmat(5, 100, 1)];
y = m + s .* z;                        % deformation values of points 1-300 (tunnelling distance 2, 4, ..., 600 m)

fid = fopen('The-Scientific-World-Journal-2013-PMC3654242-10.1155--2013--360705-tunnel-face-deformation.csv');
fgetl(fid);
C = textscan(fid, '%f %f %f %f %f', 'Delimiter', ',');
fclose(fid);
pub = C{5};
tol = 0.02;
nok = sum(abs(pub - y) <= tol);
printf('largest |published - generated| = %.4f axis units\n', max(abs(pub - y)));
printf('\n%d of 300 Figure 10 deformation values within %g of randn(''state'',0) draws 3000-3299\n', nok, tol);
if nok ~= 300, exit(1); end
