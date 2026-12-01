# RevCycleIQ – AI-Powered Healthcare Revenue Cycle Intelligence Platform





Aim: Healthcare organization process thousands of insurance claims. Some claims get denied because of incorrect coding, missing documentation, Eligiblity issues, authorization or billing errors. So our plan is make a platform where i can:

\->Analyze healthcare claims

\->Identify denial patterns

\->predict which claims are likely to get denial

\->Recommend actions to reduce denials

\->Answer questions about billibg and denial policies using a RAG-based AI assistant.



Complete Architecture:



&#x20; 		DATA SOURCES

&#x20;                     |

&#x20;     +---------------+---------------+

&#x20;     |               |               |

&#x20;  Claims CSV     Payment Data    Denial Data

&#x20;     |               |               |

&#x20;     +---------------+---------------+

&#x20;                     |

&#x20;                     v

&#x20;          DATA INGESTION LAYER

&#x20;                (Python)

&#x20;                     |

&#x20;                     v

&#x20;          DATA PROCESSING LAYER

&#x20;            (Python + Pandas)

&#x20;                     |

&#x20;                     v

&#x20;            DATA STORAGE LAYER

&#x20;               (PostgreSQL)

&#x20;                     |

&#x20;        +------------+------------+

&#x20;        |            |            |

&#x20;        v            v            v

&#x20;  ANALYTICS       MACHINE       GENERATIVE

&#x20;    LAYER       LEARNING LAYER    AI LAYER

&#x20;        |            |            |

&#x20;     SQL +       Scikit-learn   LangChain

&#x20;    Power BI     + XGBoost      + ChromaDB

&#x20;        |            |            |

&#x20;        v            v            v

&#x20;  Analytics      Denial Risk    AI Healthcare

&#x20;  Dashboard      Prediction      Assistant

&#x20;        |            |            |

&#x20;        +------------+------------+

&#x20;                     |

&#x20;                     v

&#x20;            BACKEND API LAYER

&#x20;                 FastAPI

&#x20;                     |

&#x20;                     v

&#x20;            APPLICATION LAYER

&#x20;                Streamlit

&#x20;                     |

&#x20;                     v

&#x20;             FINAL USER OUTPUT

&#x20;        Healthcare Intelligence Dashboard





Technologies used: Python, Pandas, SQL, PostgreSQL, Airflow, Power BI, SQL, DAX, Python, Scikit-learn, XGBoost, Pandas, LangChain, embeddings, ChromaDB, LLM API, RAG, FastAPI, Streamlit, Docker, GitHub.



AirFlow: It is an open source workflow for batch-oriented workflows using python. It organizes work into DAGs(Directed Acyclic Graphs) where each task represents a discrete unit of work and dependencies determine execution order.



XGboost: is a machine learning algorithm that builds multiple decision trees sequentially to improve prediction accuracy.



28/11/2026

Preparing the Datasets.

generated the datasets as of today. tomorrow we will be doing the next step too.



29/11/2026

These packages will help us:

\- sqlalchemy – connect Python to PostgreSQL.

\- psycopg2-binary – PostgreSQL database driver.

\- python-dotenv – securely load database credentials.







==================================================

EVALUATING: LOGISTIC\_REGRESSION

==================================================

Accuracy: 0.7424

Precision: 0.1878

Recall: 0.082

F1 Score: 0.1142

ROC-AUC: 0.502



Classification Report:

&#x20;             precision    recall  f1-score   support



&#x20;          0       0.80      0.91      0.85      7976

&#x20;          1       0.19      0.08      0.11      2024



&#x20;   accuracy                           0.74     10000

&#x20;  macro avg       0.49      0.50      0.48     10000

weighted avg       0.67      0.74      0.70     10000



Confusion Matrix:

\[\[7258  718]

&#x20;\[1858  166]]



==================================================

EVALUATING: RANDOM\_FOREST

==================================================

Accuracy: 0.7941

Precision: 0.093

Recall: 0.002

F1 Score: 0.0039

ROC-AUC: 0.4764



Classification Report:

&#x20;             precision    recall  f1-score   support



&#x20;          0       0.80      1.00      0.89      7976

&#x20;          1       0.09      0.00      0.00      2024



&#x20;   accuracy                           0.79     10000

&#x20;  macro avg       0.45      0.50      0.44     10000

weighted avg       0.65      0.79      0.71     10000



Confusion Matrix:

\[\[7937   39]

&#x20;\[2020    4]]



MODEL EVALUATION COMPLETED!



30-11-2026



completed all the steps in the project only testing is pending 

