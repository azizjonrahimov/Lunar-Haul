"""HaulNet (Phase 8): a small network that sits beside the marketplace.

It looks at the offers the marketplace has collected for one decision (which vehicle takes which bundle next) and
gives, for each offer: a predicted change in the fleet's cost over the next week if this offer is taken instead of the
marketplace's own pick, a band for how long the job will really take, and the chance that the job is caught by the
night or hit by a fault. A gate hands the decision back to the marketplace whenever the four members of the ensemble
do not agree that another offer is better.

features.py   what the network sees (offer and context features; the same lists drive the browser copy)
expert.py     the forward-looking teacher: copy the simulation, try each offer, roll a week forward, compare
infer.py      the forward pass in numpy (no torch), from the exported JSON
mechanism.py  HaulNet as a dispatch mechanism (the marketplace with our selector), gated or not
train.py      training (PyTorch; only needed to make a new model)

docs/phase8/BACKEND_PLAN.md section 4; the pre-registration of its evaluation is paper/atc/PREREG8.md.
"""
