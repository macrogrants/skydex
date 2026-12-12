import itertools, os
T = """* c5 grid model: Tstar {Ts} K, dust {dust}, Tin {Tin} K

I. GEOMETRY %(options)

     geometry = sphere   % c

II. PHYSICAL PARAMETERS
     1) Central source  %(options)

        central = on   % c

     1.1) Shape: %(options)

        Spectral shape = black_body   % c
        Number of BB = 1   % c
        Temperature = {Ts} K   % c
     1.2) Scale: %(options)

        Scale = T1   % Td at the inner boundary
        Td = {Tin}  K   % c

     2) External source  %(options)

        external = off   % c

     3) Dust Properties

     3.1 Chemical composition %(options)

        optical properties index = common_grain_composite   % c
        Abundances for supported grain types:
        Sil-Ow  Sil-Oc  Sil-DL  grf-DL  amC-Hn  SiC-Pg
    x = 0.00    {xs}    0.00    0.00    {xc}    0.00
        SIZE DISTRIBUTION = MRN   % c
        Tsub = 1500.   % c

     4) Density Distribution %(options)

        density type = POWD   % c
        number of powers = 1   % c
        shell's relative thickness = 1000.   % c
        power = 2.   % c

     5) Optical Depth: %(options)

        grid type = logarithmic % log grid
        lambda0 = .55 micron    % fiducial wavelength
        tau(min) = 0.3   % c
        tau(max) = 300.0   % c
        number of models = 16   % c

  III. NUMERICS

     - accuracy for flux conservation = 0.10   % c

  IV. OUTPUT PARAMETERS

       - detailed spectra for each model;           fname.s### = 2
       - images at specified wavelengths;           fname.i### = 0
       - en.density at specified radii;             fname.j### = 0
       - radial profiles for each model;            fname.r### = 0
       - detailed run-time messages;                fname.m### = 0

"""
os.makedirs("c5grid", exist_ok=True); names = []
for Ts, dust, Tin in itertools.product([3500, 4000, 4500, 8000, 15000], ["sil", "amc"], [400, 600, 800, 1000, 1200]):
    xs, xc = ("1.00", "0.00") if dust == "sil" else ("0.00", "1.00")
    n = f"c5grid/T{Ts}_{dust}_Tin{Tin}.inp"; open(n, "w").write(T.format(Ts=Ts, dust=dust, Tin=Tin, xs=xs, xc=xc)); names.append(n)
open("c5grid2_all.txt", "w").write("\n".join(" "+n for n in names)+"\n"); print(len(names), "inputs")
