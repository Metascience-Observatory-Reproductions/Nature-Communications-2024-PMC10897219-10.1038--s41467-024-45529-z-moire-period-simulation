% Regenerate the "Simulation" row of Fig. S14G's source data (sheet G, cells D2:AG2).
% Runs in MATLAB and in GNU Octave.
%
% MATLAB's default generator (a fresh session, or rng('default')) is the Mersenne Twister seeded
% with 5489. Octave's rng('default') is a different state, so the same Mersenne Twister state is
% loaded from mt19937_seed5489_state.txt (624 state words, then the position word); the first two
% draws are then 0.8147 and 0.9058, MATLAB's well-known first values.

if exist('OCTAVE_VERSION', 'builtin')
  rand('state', load('mt19937_seed5489_state.txt'));
else
  rng('default');
end
earlier = rand(1, 41);                   % draws 0-40: not found anywhere in the source data
T_ratio = 1.95 + 0.1 * rand(1, 30);      % draws 41-70: "Simulation" T*/T', Psi = 1, 4, ..., 88

fid = fopen('fig_S14G_source_data.csv');
c = textscan(fid, '%s %s %s %s %s', 'Delimiter', ',', 'HeaderLines', 1);
fclose(fid);
sim = strcmp(c{1}, 'Simulation');
published = str2double(c{5}(sim))';   % read as text: exact decimal-to-double
cells = c{4}(sim);

ok = 0;
for i = 1:30
  g = str2double(sprintf('%.15g', T_ratio(i)));   % Excel keeps 15 significant digits
  ok = ok + (g == published(i));
end
fprintf('first draws: %.4f %.4f\n', earlier(1:2));
fprintf('%s: published %.15g, generated %.15g\n', cells{1}, published(1), T_ratio(1));
fprintf('%s: published %.15g, generated %.15g\n', cells{30}, published(30), T_ratio(30));
fprintf('largest |published - generated|: %.1e\n', max(abs(published - T_ratio)));
fprintf('\n%d of 30 cells reproduced in MATLAB/Octave (equal at 15 significant digits).\n', ok);
if ok ~= 30
  exit(1);
end
