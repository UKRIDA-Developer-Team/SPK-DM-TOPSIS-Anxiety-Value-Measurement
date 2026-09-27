### Limitations

- The Kaggle data comes from university students (ages 17-29), while the target users are high-school students; that is why the model is retrained on real questionnaire data.
- Some questionnaire features are **proxies** (e.g. stress level and financial stress), so they do not mean exactly the same as the Kaggle features.
- Self-report, cross-sectional data: prone to social-desirability bias and shows no cause and effect.
- On the Kaggle data, linear regression is slightly more accurate than the Random Forest (CV MAE 0.768 vs 0.779); RF is kept for continuity with the notebook, robustness to non-linear effects, and feature importance.
- Profile B weights come from the team's judgement and are not yet validated by experts; profile C (entropy) follows the data spread only, so it weighs burnout heavily.
- Labels other than Counseling come from the notebook's quartile rule, not from the TOPSIS score; TOPSIS sets the priority order and the Counseling group (top 20% of Ci).
- Like any TOPSIS, Ci is relative to a population. The app uses a fixed reference population so one student's result does not depend on who else is uploaded.

### Ethics, fairness and privacy

- **Not a diagnosis tool.** Results are indications that help school counselors, not clinical labels.
- **Safety rule.** Students whose predicted anxiety is in the top 10% always get counseling and a referral, whatever TOPSIS decides.
- **Privacy.** Nothing is stored; uploads are processed in memory; personal columns are dropped; downloads carry no identity; the repository is private and raw data is never committed; aggregate cells with fewer than 5 people are hidden.
- **Fairness.** Prediction error and the recommendation mix are compared by gender on the Analysis page.
