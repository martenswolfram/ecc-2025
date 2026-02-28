Hi Riccardo, Hi Manon,

Please find attached an updated version of our ECC submission. I reduced it to 6 pages, and tried to address as many of the reviewer comments as possible.

I'll briefly comment on the different issues I outlined in my last email:

1.  Use more advanced PF methods than bootstrap filter for comparisons

    Earlier this week I was optimistic I could manage to implement one other reference PF solution, but unfortunately I ran out of time. Hence, the paper still only considers th bootstrap filter for comparison. However, I mentioned in several locations that advanced PF methods do exist to overcome particle degeneracy. 

2.  The systems we consider have only dimensions up to d = 4

    I tried to make it clearer in the introduction that d = 4 is usually considered high-dimensional in this context, adding a reference to the "curse of dimensionality", and the fact that other papers (including Ahmed's) consider d = 3 at maximum. 

3.  Evaluation on more realistic scenarios and against advanced PFs and KFs

    I mentioned more realistic and practical applications as future work in the summary section. 

4.  How restrictive is our usage of Gaussian basis functions?

    I emphasized that it is possible to use other trial functions (which may incorporate certain features of the true pdf), and mentioned this as potential future work in the summary section.

5.  The Galerkin-approach for nonlinear filtering exists already (paper by N.U. Ahmed)

    I added N.U. Ahmed's paper as reference and mention it in the introduction. It is different from our approach in that it considers continuous measurement updates, and it does not address the sparsity/dimension reduction techniques, as we do with our approach. I pointed at the fact that using Galerkin's method for NLF has indeed been around for a long time, but has not seemed to pick up any big interest, likely due to the computational restrictiveness for higher-dimensional systems, which is one of the key issues we are trying to address (albeit not with a huge increase of the system dimension in this paper, from d = 3 to d = 4...)
    
6.  Is our function basis dense in L_2?

    Yes, I added a comment on this.

7.  Numerical measurement updates: Verification through simulation of orthogonality of innovations

    I removed the explicit discussion of numerical integration from the paper, because it is in fact not what I ended up using in the implementation. This point is now mentioned in the summary as future work, because indeed this will likely become necessary for more general pdfs and measurement models.

8.  Comparison of our results to exact filters (V. Benes)

    I did not address this comment in any detail, because all the research I did in this direction appeared to lead to a too grand endeavor at this point, with more than questionable success probability. However, I think I improved the evaluation section in that I replaced the previous 1D-reference solution for the range-pdf, which was also a PF, by a grid-based solution. I think this is more compelling as reference solution to evaluate the 2D-PF, and as a nice side effect it sped up the computation times significantly, making some minor updates in the evaluation section in this iteration comparably easy.

All in all, I ended up not adding a lot of new content related to the reviewer comments, but seeing the content reduction from 8 to 6 pages and the limited time, I hope that you can all live with this.

@Manon, I am sorry I did not incorporate your detailed comments/suggestion, in particular with regards to 1. and 8. above (previously 9.). I hope to be able to make use of these in a potential future journal paper.

@Riccardo. Last time when submitting, I had some issues with the file size of the converted pdf being too large in the submission system. So when we have settled on the final version and it gets to submitting, I might need to reduce the size of some of the figures. However, I ended up scrapping the most data-heavy figures from the original submission, due to the reduction to 6 pages, so maybe that problem is actually fixed already.

I will be available this afternoon to address any further comments from your side, and hope that we can submit the final version not too late today :) (If not, we have until 9:00 tomorrow morning... ;) )

Thanks for all your help!

Best regards,

Wolfram