# What the maps measure

**Segment** means a group of paragraphs reaching the requested minimum size. The paragraph tool merges a short tail into the prior group. **Window** means a span of words. **Stride** is the distance between window starts. **Entropy** describes how evenly words are distributed. A single repeated word has zero word entropy.

## Fixed paragraph reference

The first five segments supply a mean and sample standard deviation for each feature. A minimum scale prevents division by a tiny spread. Subtract the mean, divide by the larger of the spread and its floor, then average the available absolute values. The initial segment has no previous vocabulary for comparison. The phrase flag is kept separate. Reference segments have no aggregate score.

## Moving reference

The mapper selects earlier windows that overlap neither the current window nor one another. It centers features on their median and uses the larger of a feature floor and 1.4826 times the median absolute deviation. Fixed mode holds the first eligible reference set. Adaptive mode updates it. The lexical change panels compare word frequencies using Jensen–Shannon divergence. The network uses a vocabulary chosen across the whole sample, so it is retrospective.

The two scores have different scales. Neither is a probability. Tokenization, quotations, speaker changes and subject changes can shift the result. Never infer a private model state from this display alone.
