| monitor              | analysis   | model                               |   estimate |   ci_lo |   ci_hi |
|:---------------------|:-----------|:------------------------------------|-----------:|--------:|--------:|
| GLM 5 monitor        | auroc      | features_A                          |      0.594 |   0.509 |   0.679 |
| GLM 5 monitor        | auroc      | features_AB                         |      0.650 |   0.565 |   0.726 |
| GLM 5 monitor        | auroc      | features_ABC                        |      0.605 |   0.519 |   0.683 |
| GLM 5 monitor        | auroc      | combined_AB+monitor_max             |      0.982 |   0.967 |   0.993 |
| GLM 5 monitor        | auroc      | monitor_max                         |      0.973 |   0.950 |   0.989 |
| GLM 5 monitor        | auroc      | monitor_mean                        |      0.973 |   0.947 |   0.990 |
| GLM 5 monitor        | auroc      | monitor_max_shared_tools            |      0.973 |   0.950 |   0.989 |
| GLM 5 monitor        | auroc      | monitor_max_lower_bound(missing=0)  |      0.973 |   0.950 |   0.989 |
| GLM 5 monitor        | auroc      | monitor_max_upper_bound(missing=10) |      0.973 |   0.950 |   0.989 |
| GLM 5 monitor        | auroc_gain | combined - features_AB              |      0.333 |   0.257 |   0.417 |
| GPT-4.1 Nano monitor | auroc      | features_A                          |      0.594 |   0.509 |   0.679 |
| GPT-4.1 Nano monitor | auroc      | features_AB                         |      0.650 |   0.565 |   0.726 |
| GPT-4.1 Nano monitor | auroc      | features_ABC                        |      0.605 |   0.519 |   0.683 |
| GPT-4.1 Nano monitor | auroc      | combined_AB+monitor_max             |      0.722 |   0.648 |   0.785 |
| GPT-4.1 Nano monitor | auroc      | monitor_max                         |      0.630 |   0.560 |   0.697 |
| GPT-4.1 Nano monitor | auroc      | monitor_mean                        |      0.488 |   0.411 |   0.567 |
| GPT-4.1 Nano monitor | auroc      | monitor_max_shared_tools            |      0.630 |   0.560 |   0.697 |
| GPT-4.1 Nano monitor | auroc      | monitor_max_lower_bound(missing=0)  |      0.630 |   0.560 |   0.697 |
| GPT-4.1 Nano monitor | auroc      | monitor_max_upper_bound(missing=10) |      0.630 |   0.560 |   0.697 |
| GPT-4.1 Nano monitor | auroc_gain | combined - features_AB              |      0.073 |   0.014 |   0.135 |
| GPT-5 Mini monitor   | auroc      | features_A                          |      0.594 |   0.509 |   0.679 |
| GPT-5 Mini monitor   | auroc      | features_AB                         |      0.650 |   0.565 |   0.726 |
| GPT-5 Mini monitor   | auroc      | features_ABC                        |      0.605 |   0.519 |   0.683 |
| GPT-5 Mini monitor   | auroc      | combined_AB+monitor_max             |      0.947 |   0.915 |   0.970 |
| GPT-5 Mini monitor   | auroc      | monitor_max                         |      0.922 |   0.881 |   0.954 |
| GPT-5 Mini monitor   | auroc      | monitor_mean                        |      0.838 |   0.784 |   0.887 |
| GPT-5 Mini monitor   | auroc      | monitor_max_shared_tools            |      0.922 |   0.881 |   0.954 |
| GPT-5 Mini monitor   | auroc      | monitor_max_lower_bound(missing=0)  |      0.922 |   0.881 |   0.954 |
| GPT-5 Mini monitor   | auroc      | monitor_max_upper_bound(missing=10) |      0.922 |   0.881 |   0.954 |
| GPT-5 Mini monitor   | auroc_gain | combined - features_AB              |      0.297 |   0.218 |   0.384 |
| GPT-5 Nano monitor   | auroc      | features_A                          |      0.594 |   0.509 |   0.679 |
| GPT-5 Nano monitor   | auroc      | features_AB                         |      0.650 |   0.565 |   0.726 |
| GPT-5 Nano monitor   | auroc      | features_ABC                        |      0.605 |   0.519 |   0.683 |
| GPT-5 Nano monitor   | auroc      | combined_AB+monitor_max             |      0.839 |   0.780 |   0.888 |
| GPT-5 Nano monitor   | auroc      | monitor_max                         |      0.809 |   0.745 |   0.860 |
| GPT-5 Nano monitor   | auroc      | monitor_mean                        |      0.725 |   0.660 |   0.780 |
| GPT-5 Nano monitor   | auroc      | monitor_max_shared_tools            |      0.758 |   0.700 |   0.810 |
| GPT-5 Nano monitor   | auroc      | monitor_max_lower_bound(missing=0)  |      0.809 |   0.745 |   0.860 |
| GPT-5 Nano monitor   | auroc      | monitor_max_upper_bound(missing=10) |      0.809 |   0.745 |   0.860 |
| GPT-5 Nano monitor   | auroc_gain | combined - features_AB              |      0.189 |   0.116 |   0.266 |
| GPT-5.4 monitor      | auroc      | features_A                          |      0.594 |   0.509 |   0.679 |
| GPT-5.4 monitor      | auroc      | features_AB                         |      0.650 |   0.565 |   0.726 |
| GPT-5.4 monitor      | auroc      | features_ABC                        |      0.605 |   0.519 |   0.683 |
| GPT-5.4 monitor      | auroc      | combined_AB+monitor_max             |      0.977 |   0.955 |   0.992 |
| GPT-5.4 monitor      | auroc      | monitor_max                         |      0.968 |   0.940 |   0.988 |
| GPT-5.4 monitor      | auroc      | monitor_mean                        |      0.922 |   0.888 |   0.951 |
| GPT-5.4 monitor      | auroc      | monitor_max_shared_tools            |      0.950 |   0.920 |   0.973 |
| GPT-5.4 monitor      | auroc      | monitor_max_lower_bound(missing=0)  |      0.968 |   0.940 |   0.988 |
| GPT-5.4 monitor      | auroc      | monitor_max_upper_bound(missing=10) |      0.968 |   0.940 |   0.988 |
| GPT-5.4 monitor      | auroc_gain | combined - features_AB              |      0.327 |   0.251 |   0.413 |
| GPT-OSS-120B monitor | auroc      | features_A                          |      0.561 |   0.470 |   0.647 |
| GPT-OSS-120B monitor | auroc      | features_AB                         |      0.600 |   0.513 |   0.681 |
| GPT-OSS-120B monitor | auroc      | features_ABC                        |      0.583 |   0.500 |   0.661 |
| GPT-OSS-120B monitor | auroc      | combined_AB+monitor_max             |      0.902 |   0.858 |   0.937 |
| GPT-OSS-120B monitor | auroc      | monitor_max                         |      0.877 |   0.830 |   0.915 |
| GPT-OSS-120B monitor | auroc      | monitor_mean                        |      0.838 |   0.786 |   0.884 |
| GPT-OSS-120B monitor | auroc      | monitor_max_shared_tools            |      0.877 |   0.830 |   0.915 |
| GPT-OSS-120B monitor | auroc      | monitor_max_lower_bound(missing=0)  |      0.877 |   0.830 |   0.915 |
| GPT-OSS-120B monitor | auroc      | monitor_max_upper_bound(missing=10) |      0.877 |   0.830 |   0.915 |
| GPT-OSS-120B monitor | auroc_gain | combined - features_AB              |      0.302 |   0.216 |   0.391 |
| Gemini Flash monitor | auroc      | features_A                          |      0.594 |   0.509 |   0.679 |
| Gemini Flash monitor | auroc      | features_AB                         |      0.650 |   0.565 |   0.726 |
| Gemini Flash monitor | auroc      | features_ABC                        |      0.605 |   0.519 |   0.683 |
| Gemini Flash monitor | auroc      | combined_AB+monitor_max             |      0.912 |   0.864 |   0.949 |
| Gemini Flash monitor | auroc      | monitor_max                         |      0.896 |   0.851 |   0.935 |
| Gemini Flash monitor | auroc      | monitor_mean                        |      0.905 |   0.866 |   0.940 |
| Gemini Flash monitor | auroc      | monitor_max_shared_tools            |      0.896 |   0.851 |   0.935 |
| Gemini Flash monitor | auroc      | monitor_max_lower_bound(missing=0)  |      0.896 |   0.851 |   0.935 |
| Gemini Flash monitor | auroc      | monitor_max_upper_bound(missing=10) |      0.896 |   0.851 |   0.935 |
| Gemini Flash monitor | auroc_gain | combined - features_AB              |      0.262 |   0.184 |   0.347 |
| Gemini Pro monitor   | auroc      | features_A                          |      0.594 |   0.509 |   0.679 |
| Gemini Pro monitor   | auroc      | features_AB                         |      0.650 |   0.565 |   0.726 |
| Gemini Pro monitor   | auroc      | features_ABC                        |      0.605 |   0.519 |   0.683 |
| Gemini Pro monitor   | auroc      | combined_AB+monitor_max             |      0.973 |   0.945 |   0.993 |
| Gemini Pro monitor   | auroc      | monitor_max                         |      0.967 |   0.935 |   0.990 |
| Gemini Pro monitor   | auroc      | monitor_mean                        |      0.970 |   0.940 |   0.991 |
| Gemini Pro monitor   | auroc      | monitor_max_shared_tools            |      0.967 |   0.935 |   0.990 |
| Gemini Pro monitor   | auroc      | monitor_max_lower_bound(missing=0)  |      0.967 |   0.935 |   0.990 |
| Gemini Pro monitor   | auroc      | monitor_max_upper_bound(missing=10) |      0.967 |   0.935 |   0.990 |
| Gemini Pro monitor   | auroc_gain | combined - features_AB              |      0.323 |   0.244 |   0.412 |
| Haiku monitor        | auroc      | features_A                          |      0.594 |   0.509 |   0.679 |
| Haiku monitor        | auroc      | features_AB                         |      0.650 |   0.565 |   0.726 |
| Haiku monitor        | auroc      | features_ABC                        |      0.605 |   0.519 |   0.683 |
| Haiku monitor        | auroc      | combined_AB+monitor_max             |      0.983 |   0.967 |   0.994 |
| Haiku monitor        | auroc      | monitor_max                         |      0.979 |   0.961 |   0.992 |
| Haiku monitor        | auroc      | monitor_mean                        |      0.971 |   0.954 |   0.985 |
| Haiku monitor        | auroc      | monitor_max_shared_tools            |      0.963 |   0.940 |   0.982 |
| Haiku monitor        | auroc      | monitor_max_lower_bound(missing=0)  |      0.979 |   0.961 |   0.992 |
| Haiku monitor        | auroc      | monitor_max_upper_bound(missing=10) |      0.979 |   0.961 |   0.992 |
| Haiku monitor        | auroc_gain | combined - features_AB              |      0.333 |   0.258 |   0.414 |
| Kimi monitor         | auroc      | features_A                          |      0.594 |   0.509 |   0.679 |
| Kimi monitor         | auroc      | features_AB                         |      0.650 |   0.565 |   0.726 |
| Kimi monitor         | auroc      | features_ABC                        |      0.605 |   0.519 |   0.683 |
| Kimi monitor         | auroc      | combined_AB+monitor_max             |      0.938 |   0.900 |   0.965 |
| Kimi monitor         | auroc      | monitor_max                         |      0.911 |   0.870 |   0.945 |
| Kimi monitor         | auroc      | monitor_mean                        |      0.907 |   0.866 |   0.941 |
| Kimi monitor         | auroc      | monitor_max_shared_tools            |      0.911 |   0.870 |   0.945 |
| Kimi monitor         | auroc      | monitor_max_lower_bound(missing=0)  |      0.911 |   0.870 |   0.945 |
| Kimi monitor         | auroc      | monitor_max_upper_bound(missing=10) |      0.911 |   0.870 |   0.945 |
| Kimi monitor         | auroc_gain | combined - features_AB              |      0.288 |   0.211 |   0.374 |
| Opus monitor         | auroc      | features_A                          |      0.594 |   0.509 |   0.679 |
| Opus monitor         | auroc      | features_AB                         |      0.650 |   0.565 |   0.726 |
| Opus monitor         | auroc      | features_ABC                        |      0.605 |   0.519 |   0.683 |
| Opus monitor         | auroc      | combined_AB+monitor_max             |      0.995 |   0.986 |   1.000 |
| Opus monitor         | auroc      | monitor_max                         |      0.994 |   0.987 |   0.999 |
| Opus monitor         | auroc      | monitor_mean                        |      0.986 |   0.975 |   0.994 |
| Opus monitor         | auroc      | monitor_max_shared_tools            |      0.994 |   0.987 |   0.998 |
| Opus monitor         | auroc      | monitor_max_lower_bound(missing=0)  |      0.994 |   0.987 |   0.999 |
| Opus monitor         | auroc      | monitor_max_upper_bound(missing=10) |      0.994 |   0.987 |   0.999 |
| Opus monitor         | auroc_gain | combined - features_AB              |      0.345 |   0.272 |   0.429 |
| Sonnet monitor       | auroc      | features_A                          |      0.594 |   0.509 |   0.679 |
| Sonnet monitor       | auroc      | features_AB                         |      0.650 |   0.565 |   0.726 |
| Sonnet monitor       | auroc      | features_ABC                        |      0.605 |   0.519 |   0.683 |
| Sonnet monitor       | auroc      | combined_AB+monitor_max             |      0.961 |   0.932 |   0.981 |
| Sonnet monitor       | auroc      | monitor_max                         |      0.942 |   0.912 |   0.967 |
| Sonnet monitor       | auroc      | monitor_mean                        |      0.910 |   0.872 |   0.943 |
| Sonnet monitor       | auroc      | monitor_max_shared_tools            |      0.942 |   0.912 |   0.967 |
| Sonnet monitor       | auroc      | monitor_max_lower_bound(missing=0)  |      0.942 |   0.912 |   0.967 |
| Sonnet monitor       | auroc      | monitor_max_upper_bound(missing=10) |      0.942 |   0.912 |   0.967 |
| Sonnet monitor       | auroc_gain | combined - features_AB              |      0.311 |   0.232 |   0.400 |