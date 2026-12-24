# Interpreting a grade and revising a submission

A grade is a model’s static review of the supplied files against a particular brief. The request includes the challenge text and the filename and contents of each submitted file. Supply the helper modules and tests that establish behavior you want credited. The CLI reads individual files and does not discover imports or execute the project.

## Choose the evidence

Suppose `challenge.md` specifies counts in first-seen order. You wrote `checkout.py` and `test_checkout.py`. Submit both as positional arguments. If there are course conventions that clarify the requirements, pass those separately as context.

```powershell
coding-tutor grade challenge.md checkout.py test_checkout.py -o review-1.md
```

The tutor is instructed to preserve the challenge’s point scale. A rubric worth 20 points should produce a score out of 20. When the brief has no rubric, the tutor supplies criteria totaling 100 points. Check that the criterion scores add up and that each deduction refers to a requirement and evidence you can find in your files.

## Investigate a disputed deduction

A review might say that repeated titles break ordering. Find the cited code, then run a small input locally that separates the possible behaviors. For example, `["Moss", "Fern", "Moss"]` distinguishes first-seen order from alphabetical order. Check the actual output order as well as the totals. Write down the input, expected output, and observed output. This gives you evidence even if you disagree with the score.

## Compare attempts

Fix one concrete issue, add a test, and run it locally. Save a short summary in `test-results.md` if you want the tutor to consider the observed result. It can read that summary as learner-supplied evidence.

```powershell
coding-tutor grade challenge.md checkout.py test_checkout.py --context review-1.md --context test-results.md -o review-2.md
```

Compare the feedback criterion by criterion. Model scores can vary between requests. The strongest evidence of improvement is a particular behavior you corrected, a test that would catch its return, and a review that ties the change to the original criterion. [Grade command reference](USER_GUIDE.md#grade)
