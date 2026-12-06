<h3 id="p4-detail">Paper 4 in detail</h3>

**<!--@paper:p4:title-->**

Azizjon Rahimov, Roatify Research · preprint · <!--@paper:p4:version--> ·
[Paper source, data and pre-registration](https://github.com/azizjonrahimov/Lunar-Haul/tree/main/paper/p4)

**Abstract.** <!--@paper:p4:abstract-->

**Keywords:** <!--@paper:p4:keywords-->

The spray maps, pads and road closures it studies are on [Landing Safety](../landing-safety/).

#### Proved, tested, assumed: paper 4's own table

<!--@paper:p4:proved-->

<h3 id="p3-detail">Paper 3 in detail</h3>

**<!--@paper:p3:title-->**

Azizjon Rahimov, Roatify Research · preprint · <!--@paper:p3:version--> ·
[Paper source, data and pre-registration](https://github.com/azizjonrahimov/Lunar-Haul/tree/main/paper/p3)

**Abstract.** <!--@paper:p3:abstract-->

**Keywords:** <!--@paper:p3:keywords-->

The market it prices is shown at work on [Cargo Dispatch](../dispatch/).

#### Proved, tested, assumed: paper 3's own table

<!--@paper:p3:proved-->

<h3 id="p2-detail">Paper 2 in detail</h3>

**<!--@paper:p2:title-->**

Azizjon Rahimov, Roatify Research · preprint · <!--@paper:p2:version--> ·
[Paper source, data and pre-registration](https://github.com/azizjonrahimov/Lunar-Haul/tree/main/paper/p2)

**Abstract.** <!--@paper:p2:abstract-->

**Keywords:** <!--@paper:p2:keywords-->

The safety program it checks can be watched at work in the [encounter sandbox](../traffic/#sandbox).

#### Proved, tested, assumed: paper 2's own table

<!--@paper:p2:proved-->

<h3 id="p1-detail">Paper 1 in detail</h3>

**<!--@paper:p1:title-->**

Azizjon Rahimov, Roatify Research · preprint · <!--@paper:p1:version--> ·
[Paper source, data and pre-registration](https://github.com/azizjonrahimov/Lunar-Haul/tree/main/paper/p1)

**Abstract.** <!--@paper:p1:abstract-->

**Keywords:** <!--@paper:p1:keywords-->

#### P1 in numbers

Every number below is read from the paper's values file (`paper/p1/values.json`) when this site is built.

- **Scale.** <!--@v:p1:P1-N-RUNS-ALL--> pre-registered simulated years under <!--@v:p1:P1-N-REGIMES--> decision regimes.
- **Waiting for Earth.** At <!--@v:p1:P1-LOAD-MAIN--> load, a pooled dispatcher on Earth that stops when Earth sets kept urgent cargo waiting <!--@v:p1:P1-H2-STRICT-MINUS-O--> longer than the full-information marketplace (95 % CI <!--@v:p1:P1-H2-STRICT-MINUS-O-CI-->). Planning ahead before each blackout left <!--@v:p1:P1-PLAN-MINUS-O--> of extra wait (95 % CI <!--@v:p1:P1-PLAN-MINUS-O-CI-->).
- **Deciding on the Moon.** The robots' own auction, at message loss <!--@v:p1:P1-LOSS-MAIN-->, kept urgent cargo waiting <!--@v:p1:P1-H3A-DIFF--> than the full-information marketplace (90 % CI <!--@v:p1:P1-H3A-CI90-->): not distinguishable from zero, but too wide to show equivalence.
- **Learned bids.** A learned linear correction to the bids, with <!--@v:p1:P1-LIN-N-WEIGHTS--> weights, cut the urgent wait by <!--@v:p1:P1-H4-LIN-DIFF-30--> against hand-built bids (<!--@v:p1:P1-H4-LIN-PCT-30-->; 95 % CI <!--@v:p1:P1-H4-LIN-CI-30-->). A <!--@v:p1:P1-MLP-N-PARAMS-->-parameter network trained the same way did not: its difference was <!--@v:p1:P1-H4-MLP-DIFF-30--> (95 % CI <!--@v:p1:P1-H4-MLP-CI-30-->). <!--@p1l:rerun--> <!--@p1l:guard--> [Cargo Dispatch](../dispatch/) shows the robots bidding for a job.
- **What sharing is worth.** The gain from pooling is cargo that owners working alone had not delivered by the end of the year. On cargo that both deliver, owners alone with Earth always in view waited <!--@v:p1:P1-H1-DELIV-DIFF--> longer than the pooled fleet (interval <!--@v:p1:P1-H1-DELIV-DIFF-CI-->); the much larger difference in urgent wait, <!--@v:p1:P1-H1-DIFF-30-->, counts urgent cargo not delivered by the end of the year with its wait up to then, so its size depends on the one-year horizon, and lifts by two owners' rovers account for <!--@v:p1:P1-H1-TEAM-SHARE--> of it.

#### Proved, tested, assumed: paper 1's own table

<!--@paper:p1:proved-->
