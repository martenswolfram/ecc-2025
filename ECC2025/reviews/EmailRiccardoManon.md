Hi Riccardo, Hi Manon,

Sorry I took this long to address the reviews for our ECC submission.

I have finally gone through the reviews and comments in detail and collected some thoughts on if and how we can address the different proposed improvements. I have attached a document in which I address the different comments in detail, please let me know if there are any problems with the document (e.g. if my comments don't show properly).

I'll go through the main points that were made by the different reviewers and try to outline what I think we can/should do about them.

1.  Use more advanced PF methods than bootstrap filter for comparisons

    I guess we were prepared for this criticism. We decided to use just the basic bootstrap filter in order to illustrate the general problem of particle degeneracy, but without claiming that advanced PF solutions could not mitigate this. In principle I see the following options:

    a) In addition to the bootstrap filter, compare our results with advanced PF methods that do avoid particle degeneracy, just to make it very clear that we are aware of this, and do not claim to "outperform" PFs in general.

    b) Compare with more advanced PF methods that also face particle degeneracy, to make a stronger argument than our current version. Of course this would not change the fact that other PF solutions certainly exist to overcome this.

    c) Leave everything as it is, but emphasize (even more) that our point is not: "No PF solution exists for this issue".

    Seeing that a) and b) would entail a significant amount of additional work and would require additional space in the paper, without much gain in the message we convey, I would go for option c)

    Also worth mentioning that this point is actually not picked up explicitly by the AE.

2.  The systems we consider have only dimensions up to d = 4

    A classic among the typical criticism you get in this context. This point is addressed in the introduction of the paper: Other solutions in this context usually do not go beyond d=3, e.g. the new reference by Ahmed (which is nice). To make this more clear we can add a comment on this in the text body, rather than only in the intro.

3.  Evaluation on more realistic scenarios and against advanced PFs and KFs

    Yes, more realistic examples (e.g. real data) would be nice, but can be justified as out of scope for this paper, in my opinion. We did not compare with KF extensions because of the strongly non-Gaussian pdfs considered. Reviewer 5 mentions systems with unknown dynamics: These can also be modeled by diffusion processes, we can add a comment about this.

4.  How restrictive is our usage of Gaussian basis functions?

    I think we demonstrated that Gaussian basis function can be used to describe significantly non-Gaussian pdfs. I can try to emphasize more that other basis functions can also be used. In partciular, these can entail certain properties of the true pdfs such as certain non-Gaussian features. Also, adaptive methods are proposed in our future work to increase flexibility. Reviewer 5 mentions systems with physical constraints: In fact, I showed in my PhD thesis how the basis functions can be used to incorporate such hard constraints... But I would consider this out of scope for this paper.

5.  The Galerkin-approach for nonlinear filtering exists already (paper by N.U. Ahmed)

    Yes, N.U. Ahmed is a very important reference, and we need to put our approach in context with that, sorry that I missed that. At the same time, I think that reference [14] in our paper is much closer to our approach than N.U. Ahmed, and hence more problematic in terms of novelty. Putting our work in context with N.U. Ahmed is a necessary improvement of our paper, but I see this in the introduction section, and not beyond that. I think it will be possible to highlight the differences/improvements of our approach.

6.  Is our function basis dense in L_2?

    I admit that I need to look into this, but I think that we can add a valid comment on denseness of our approach with respect to an appropriate inner product/norm.

7.  Numerical measurement updates: Verification through simulation of orthogonality of innovations

    I honestly do not even understand what exactly is meant here, but I expect that such an analysis would be too elaborate to carry out in the current revision.

    About the numerical computation of innovations, there is one more thing to add: I realized in hindsight that in fact *all* the measurement updates that we consider can be computed analytically for Gaussian basis functions. We could thus circumvent this whole point by avoiding numerical integration entirely. The question is, would we deviate too much from our original submission by doing that?

    I am sorry that I realized this too late, but in fact I would have preferred this option in the first place. Numerical integration could be mentioned as a potential extension for more general measurement models.

    I will need to take another look into this and see how much it undermines any of the previous points we made. But I would lean towards updating the paper in that regard.

8.  Comparison of our results to exact filters (V. Benes)

    Reviewer 8: "More importantly, sever year ago, following V. Benes wexamples ork on finite dimensional filters (in 1980), some other nonlinear examples were discover	precisely for the model used in this paper, it will be essential to compare your simulatins to these exact filters. "

    It would be good to know what they mean by “precisely for the model used in this paper”, because we consider multiple example problems. I assume the 2D localization problem is meant. For this it would of course be nice to use an exact reference solution, if it exists. I can try to do more research on this, but even if it’s possible, I cannot estimate how much effort it would be to update the results section.

