Remarks: 

Abstract:
- I dislike the (1) and (2) enumeration in the abstract. These kind of listings feel unprofessional to me and shall be replaced by a simple sentence style phrasing
- "at real dataset sizes" is a misconception introduced by me. There are infact datasets with N<2000 that only become feasible because of the sparse attention. However the datasets deepcell and vanvliet that we tested have N in the ranges N>500 (verify that this is actually the case) -> rephrase
- The abstract does not mention the probing experiments and concat experiments on the feature space at all. They should at least be mentioned as part of the experiments we conducted

Introduction: 
- the reference to trackastra seems to be dead: [?, ?]
- the link to the vanvliet also seems to be dead
- reference to the probing experiments are lacking aswell

Contributions:
- the formatting for this sucks. It is a list but there are no new lines. I rather have a dense text without any fluff.
- iv) seems to come to a wrong conclusion. In the latest labbooks the failure of SSL is not traced to the feature quality but rather to the node-centric architecture. Mention the probing here aswell 
  
Background and Related Work:
- Trackastra reference is dead [?, ?]
- compare the mathematical problem description to the raw tex from trackastra which you can find in the "papers" directory. Check that the definitions and symbols that are used are identical. 

Flash Attention:
- references are dead for fa and fa-2

Sparse Attention Approaches:
- neighboorhood attn reference is dead.
- Using short terms like NA need an introduction and an index of abbrev
- NSA ref dead
- all the refs are dead.
- the formatting for the bold sections is of as Gather-KNN has intend and the others not
  - either do a subsubsection here or find another way as it is unclear that there is a hierarchy here

Self Supervised Pre-Training for Tracking:
- refs are dead
- check again that "our approach" matches the initial proposal.

Higher Order Cell Tracking:
- the (1), (2) listing seems of. Use a proper text style phrasing.
- refs are dead
- HOCT needs a proper full worded introduction first and can only then be used as a registered abbrev.

Feature Dropout: 
- use registered abbrev for HOCT
- citation for the numbers are missing

Scheduled Modality Fading:
- this section is the most critical: both of the referenced literature are only mildly related to our research. I am questioning if it is reasonable to mention them at all
- refs are dead
- if they "motivated" our work and there is no such application of a similar procedure in our domain we need to justify why it transfers without producing a bunch of nonsense fluff

Methodology:
- do not focus on the 200-300 regime to much -> it would be interesting to have a short section that analyzes the dataset statistically in terms of the distribution of N and other interesting things to have a more informed choice 
- was the "low label regime" explicitly mentioned or does it follow from the proposal. If not we might be missing the target

Efficient sparse attention architectures:
- NSA needs to be properly cited.

Efficient sparse attention: Architectures and Analysis:
- the baseline model runs out of memory on a 24 GB GPU -> how was this tested. We only have the local A500 with 4GB of VRAM and the H100 with >90GB of VRAM. Is this a theoretical calculation?
-  Nvidia RTX 4090 GPU this is completely hallucinated and I have no idea where you took this from. We either ran on a A500 laptop GPU or on an H100 on the cluster
-  ref for FA-2 is dead
-  although this might be correct we still want to verify that the $o_i$ math formula is not some non-sense but is a reasonable precise mathematical description
-  At N ≥ 2000, gather-based attention was the
fastest sparse variant we evaluated, reaching up to 5.9× speedup over the
masked baseline at N = 8192 with a memory footprint of 385 MB (versus
out-of-memory for the baseline). -> this is only partly true. It is better than the baseline but will still always lose against the new MASK-KNN version we implemented later.. check on this again to get a clear picture when to use what
- also again it is claimed that the Mask-based KNN is worse for N>512. I think that is not the case. 
- a lot of the figures like figure 1 do NOT present a FULL comparison of ALL the configs that where discussed in this section. If the data is not there we need to remeassure! Incomplete graphs are useless. As you cannot see the image you need to trace back the image to its generation and then analyze which parts are integrated into the graph
- NSA ref is dead
- architecture is fundamentally mismatched to
the bidirectional encoder-decoder transformers used in this domain is a claim without any hedging. It might be absolutely appropriate and valuable but you need to verify it first.

Integration and verification:
- can cos-sim show numerical equiv? is this mathematically sound?
- the "All three configuration --" has a weird dash that seems like an odd formatting choice. Reformulate.
- introducing the terms "effective receptive field" without any introduction seems of. 
- "For deployment" is also an odd phrasing for a scientific work. This is not meant for a business but as research
- the "for deployment" style recommendation belongs in the next section anyways...

Limitations and Recommendations:
- citing the graphs seems reasonable here

SSL Pretraining via Geometric Distortions:
- it has to be mentioned that the distortions have to be biologically meaningful. Ideally cite a paper here that does similar transformations like the other CLR papers we looked at and are mentioned in the labbook/
- "We explore two objectives:" is weirdly formatted because of the indent and does not serve as a clear introduction to the two next paragraphs
- the short discussion on which features where used do also deverse a short highlighted paragraph. This is an important detail of SSL.

Implementation Details:
- Putting the hardware and software specs as a first thing to an "Implementation Details" section is certainly an odd choice. Give a proper introduction. Also this is factually inaccurate. We used both the H100 on the TU Dresden HPC aswell as the local A500 laptop GPU. 

Model Configuration:
- If we do not argue WHY we chose the different parameters or there is any substancial analysis we can use a table instead and refer to it while shortening the sections

Training Protocol:
- same thing for the parameters as for model configuration
- we did not do any substantial hyperparameter analysis -> out of the scope of this research
- ref for vanvliet is dead
- are you sure we only used the TINY dataset of 31/2? This can surely not be enough to train a transformer model on a complex task like tracking from scratch -> investigate further
- we are can I find the experiment where we trained 5 independently seeded models?

Profiling:
- cite the profiler somehow
- we should probably go into more detail here
- this section is especially interesting as it sort of "proofs" that our implementation actually achieves a speedup

Equivalence Validation:
- "The validation required only 2 GPU-minutes com-
pared to 600+ GPU-minutes for full training — a 300× reduction in experimental
cost." -> I do not get the point you are trying to make here?

SSL Pretraining Protocol:
- are the ranges something you would document like this in a paper. Can you find literature with a similar procedure?


Evaluation and Discussion:
- like it. Keep it as is

Attention Speed:
- which is far above the real dataset
range of N ≈ 200–300 (shaded region in the figure) -> there is no such thing as a "real" dataset range. This was a misconception I spread earlier. Rather we can comment on the datasets we used for our analysis (vanvliet and deepcell) if we include a quantitative statistical analysis on the datasets (can be in appendix aswell)
- Figure 1 still has the "real dataset" range that is NOT scientific. We can either show the "vanvliet range" or similar. Also it does NOT include all the configs we tested on. Same issue for the caption of Figure 1

Profiler Analysis:
- the legend in figure 2 is overlapping with the SPARSE Gather bar. It currently sits in top left corner of the chart. It should be in top right corner instead. A relative comparison using a pie chart would be a nice addition in the appendix that we can reference. This should already exist and is referenced in the progress_roadmap.html

Training Convergence:
- you mention K=-1 as a config but it is unclear that this refers to a K=all. Remove -1 and just say the full baseline...

Tracking Accuracy:
- the AOGM for K=16 is significantly lower than the baseline. How can we explain this? How did we meassure this? single run? is this a representative finding? How does this relate to the AOGM reduction that was achieved through a different architecture in the HOCT ?
  
SSL Pretraining:
- the features are not the bottleneck as the newest labbook/ entries show. Rather its an architectural node centric bottleneck. However just commenting on "this is a node centric bottleneck" is not a proper replacement of this argumentation. Our analysis needs to go deeper than this. We need to explicitly say WHY the explicit approaches failed. We have detailed labbook/ entries on this. We can support our argumentation using the quantitative findings from our experiments. This section needs some HEAVY rework!
- Figure 5 is also very weak. It just shows some loss going down and the final losses that are not better than "from scratch". This is not a meaningful graph. We can either do better with the meassurements we have or we have to remeassure.

CNN Feature Injection:
- during my analysis I have never read the term ScaledCNN. If you are using such terminology, then CITE where you took it from.
- "over two weeks" is misleading. It reads like we ran the experiments for "two weeks" which we did not. Remove the time.
- this section is aswell not very well motivated and is lacking clear reference to existing literature that show why this was worth a try in the first place 
- from table 2 it is unclear why all of the runs finished almost at 0.5x of the total training time for baseline early. Explain that there was early stopping as the convergence was hindered.
- This section also has to many figures why giant captions. I'd rather have a detailed explanation on WHY we chose the different methods starting from earliest experiments and how went tried to impove upon them and then shortly reference the Figures. For the variants of experiments aswell as for detailed explanations on the methodology we employed like the lambda(t) we can refer to a seperate Appendix section outlining this in detail
- Figure 6 feels very unprofessional in general. It of course shows that the CNN is ahead first and then gets "stuck". This does not NEED to be in the graph. The caption can explain this. 
- this ENTIRE section needs to be motivated by our PROBING experiments first. This means that we need to show which FEATURES are actually suitable for the model. Remember the CNN vs 49D vs 7D vs DinoV2 feature comparison.
- the scheduled decay is presented like a de novo approach that "we" developed which it is not. It needs to be properly cited and argued for WHY it might apply to our domain
- The 1.0 -> 0.5 short forms feels very unprofessional. Either put it into words or leave out the details and put it to the appendix instead.

Cross-Dataset Generalization (Deepcell)
- cite is dead
- held out data is not the correct phrasing here as the data is from a complete different dataset. 
- it is also confusing that we do not show our new KNN approach here but only eval the CNN based versions which all seem to be performing worse. 
- this section is important but needs to be expanded. It has the narrow perspective on the CNN feature addition which is not appropriate.
  
Edge Probing: Which Features Encode Cell Identity?
- as this section motivates the CNN analysis it shall be BEFORE that. 
- It should ideally also be mentioned in the Methodology and Implementation chapters
- the Table 4 and Figure 8 render in a weird cutoff border view with grey lines indicating a narrower width. This should not be the case
- including both Fig 8 and 9 might be to much for this section. Refer to the appendix instead. 

Which Sparse Tracking Architecture is best for cell tracking?
- properly cite using the citation feature! This is inacceptable: "Gallusser & Weigert, ECCV 2024"
- the roman enumeration (i), (ii)... makes for ugly unreadable formatting and text. Use proper prose text.
- it again includes the biased N=200-300 assumption which is wrong but we can again refer to the datasets we used for analysis and the section where we perform a deep analysis in the appendix (deepcell and vanvliet)
- the Gather-KNN vs Mask-KNN contains to much recap on HOW they do it. This was already introduced in the methods. We need to motivate WHY we make the choice. Thats it.
- "Whether mask-KNN’s scatter-based mask construction remains viable at N ≥ 2048 is an open question for future
benchmarking." -> Why didnt we benchmark this? not enough vram?
- The equiv validation was already done and analysed in previous chapters. To much detail here. A short comment with a reference is enough.
- "caveat" feels weird and unscientific for a section name. The section again includes the 200-300 bias. You can name the exact fraction and TOTAL training speedup here aswell. 
- I also do not think that we have PROVED that KNN is a regularization on the training. This is an ASSUMPTION we made but the proof is likely still vague. Either we get more sound evidence or we just show that it performs as well as the baseline

Conclusion and Perspective:
- remove "real dataset" bias
- we never tested on a 24 GB GPU. Either this is a theoretical estimate or a hallucination.

CNN Feature Injection:
- we did not ran two weeks compute. remove this. misleading.
- "richer features add
noise without signal, and architectural changes (not feature engineering) are the
path to improvement" this directly contradicts what we stated earlier but is likely correct. Some hedging is still appropriate

SSL Pretraining:
- cite is dead
- hedging for the architectural dominant cause please.

Summary of Recommendations:
- This section is likely obsolete. This is also not common practice. It is just restating was has been previously said. Get rid of it.

Limitations:
- cites are dead
- we also ran several experiments aswell as the full scale training on the H100
- "NSA itself is architecturally
mismatched to this domain: it is 13–36× slower than sparse KNN variants
at cell-tracking sequence lengths and its causal attention design conflicts with
the bidirectional encoder-decoder transformers used in practice (Section 3.2)" remove this. This has nothing to do with the section and we have stated this before
- think about other limiations of this approach like the lack of hyper parameter optimization and other pressing issues (needs further investigation)

Future Work:
- this section is weirdly cropped into a box (likely by the Appendix being on the same page, causing the width to shrink) -> force a new page afterwards
- "We identify the most impactful next step as replacing the 7-dimensional regionprops with learned embeddings from a lightweight CNN encoder on local
image crop" -> havent we discarded this as unfeasible already as we decided it is NOT a feature issue?
- remove the (a),(b)... listing and find a PROSE approach in written text
- no H200 or H100. They do not matter to the goal
- ball/grid based was NEVER something we considered. Remove it
- different SSL techniques might be interesting
- the HOCT integration NEEDs to be addressed
- here is where we want to LEAD over to the NEXT paper that is already planned....

Appendix:
- the figures in the appendix contain the same flaws as the figures in the main content of the paper. I want you to resolve them aswell
- same goes for misunderstandings like the N=200-300 issue and other wrong assumptions


Reproducibility:
"(we verified that 60 of 63 configuration parameters
are identical)" remove this remark. It is already everywhere.
Future work before finishing the report:
- test the model on a LARGE N dataset
- what would be interesting to see is: run the model WITHOUT ANY spatial cutoff. It was assumed that this is necessary but maybe we can achieve the same eval results without it and STILL get the speed-up. we already did this experiment: "On synthetic
identity-association tasks, dense FlashAttention converges to 5× worse final loss
than sparse variants (0.504 vs. 0.108 at N = 512, Section 3.2), as the model
learns global position shortcuts rather than local cell-identity features." but this is far from a properly training.