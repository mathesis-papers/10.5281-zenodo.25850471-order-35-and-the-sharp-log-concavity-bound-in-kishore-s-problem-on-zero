Order 35 and the sharp log-concavity bound in Kishore's problem on zero forcing with subcubic complements

Run tectonic note.tex with Tectonic 0.17.0, or run pdflatex note.tex twice.
The bibliography is embedded. The fonts are Latin Modern.

Run python3 check.py with Python 3.10 or later and the standard library.
The program checks the 575 large-component inequalities, generates 2,571
connected subcubic graphs up to isomorphism, and tests the 68,173 component
inequalities for ambient orders from max(5,m) to 35. The only exceptions
are the two six-vertex graphs of Section 4 at 35. For Section 5 the program checks the slope
and order-35 inequalities for each profile. It counts the 38 completions at
order 35 and checks the example by forward forcing on every white set of
size zero through four. A separate dynamic program minimizes the number
of twin pairs for each exterior order and counts the ties. It checks the
period-three formula for orders 35 through 150 by assertion. The proof
for every order from 35 onward is in Section 5.

The Lean theorem linked in the note gives the least order. The classification,
sharp bound and enumeration of maximizers use the written proof and finite
calculations. The code requires no additional data.

Copyright 2026 Haobo Ma and Wenlin Zhang. CC BY 4.0.
