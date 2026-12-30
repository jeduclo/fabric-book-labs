-- Lab 11.5: run in a SQL database in Fabric (not in a warehouse)
CREATE TABLE dbo.ProductVectors (ProductID int NOT NULL PRIMARY KEY, Product varchar(50) NOT NULL, Description varchar(200) NOT NULL, Embedding vector(10) NOT NULL);
CREATE TABLE dbo.QuestionVectors (QuestionID int NOT NULL PRIMARY KEY, Question varchar(200) NOT NULL, Embedding vector(10) NOT NULL);
GO
INSERT INTO dbo.ProductVectors VALUES (1, 'Canvas tent', 'waterproof shelter for sleeping outdoors with family camping in rain', CAST('[0.45290,0.42600,-0.55287,-0.40071,-0.09874,-0.03531,-0.04571,-0.31805,-0.00115,0.18145]' AS vector(10)));
INSERT INTO dbo.ProductVectors VALUES (2, 'Sleeping bag', 'warm bed for sleeping outdoors on cold camping nights', CAST('[0.47659,0.68808,-0.02314,-0.15704,0.21703,0.16358,-0.01691,-0.25234,0.22842,-0.29021]' AS vector(10)));
INSERT INTO dbo.ProductVectors VALUES (3, 'Trail backpack', 'bag to carry gear while hiking long trail days', CAST('[0.39084,-0.29849,0.27501,-0.12465,-0.06957,-0.10192,0.76097,-0.14443,0.22433,0.03857]' AS vector(10)));
INSERT INTO dbo.ProductVectors VALUES (4, 'Camp stove', 'burner for cooking hot meals while camping outdoors', CAST('[0.26129,0.47271,-0.38439,0.19036,0.04709,0.09843,0.39461,0.56411,-0.18875,0.05302]' AS vector(10)));
INSERT INTO dbo.ProductVectors VALUES (5, 'Enamel mug', 'cup for hot coffee and tea at camp', CAST('[0.16894,0.06817,-0.15733,0.75773,-0.13295,-0.25557,0.09332,-0.38714,-0.33765,-0.11101]' AS vector(10)));
INSERT INTO dbo.ProductVectors VALUES (6, 'Steel bottle', 'bottle keeps water cold and tea hot while hiking', CAST('[0.51937,-0.08527,-0.03955,0.62050,-0.05527,-0.00575,-0.19028,0.12415,0.51210,0.13944]' AS vector(10)));
INSERT INTO dbo.ProductVectors VALUES (7, 'Rain jacket', 'waterproof coat keeps you dry hiking in rain', CAST('[0.61710,-0.30180,-0.26335,-0.24426,-0.41638,-0.26261,-0.35118,0.15204,-0.04970,0.08853]' AS vector(10)));
INSERT INTO dbo.ProductVectors VALUES (8, 'Wool socks', 'warm socks keep feet dry on cold hiking days', CAST('[0.60527,0.07220,0.57878,-0.04586,-0.04718,-0.06157,-0.17233,0.20623,-0.14417,-0.43854]' AS vector(10)));
INSERT INTO dbo.ProductVectors VALUES (9, 'Fleece hat', 'warm hat for cold winter days', CAST('[0.40713,0.27045,0.63709,0.00426,0.21982,-0.01791,-0.09252,-0.05649,-0.22592,0.49372]' AS vector(10)));
INSERT INTO dbo.ProductVectors VALUES (10, 'Paddle', 'light paddle for canoe and kayak on water', CAST('[0.25711,-0.40458,-0.22612,0.14558,0.68321,0.45383,-0.13402,-0.05454,-0.06479,-0.00379]' AS vector(10)));
INSERT INTO dbo.ProductVectors VALUES (11, 'Dry bag', 'waterproof bag keeps gear dry in canoe and kayak', CAST('[0.62120,-0.62068,-0.25819,-0.22226,0.20212,-0.05870,0.13506,-0.02094,-0.21077,-0.07352]' AS vector(10)));
INSERT INTO dbo.ProductVectors VALUES (12, 'Trail mix (chilled)', 'snack food with nuts and fruit for hiking energy', CAST('[0.14476,-0.08891,0.09788,0.05986,-0.58346,0.77133,0.03680,-0.09519,-0.10697,0.02746]' AS vector(10)));
INSERT INTO dbo.QuestionVectors VALUES (1, 'something to keep me dry in the rain', CAST('[0.56305,-0.18206,-0.25171,-0.38045,-0.34043,-0.30830,-0.37867,0.09785,-0.27413,-0.05175]' AS vector(10)));
INSERT INTO dbo.QuestionVectors VALUES (2, 'cook a hot meal outdoors', CAST('[0.41839,0.54649,-0.45654,0.43817,0.00462,0.01928,0.29110,0.20098,-0.00056,0.01858]' AS vector(10)));
INSERT INTO dbo.QuestionVectors VALUES (3, 'gear for a canoe trip on water', CAST('[0.44149,-0.55870,-0.18897,0.11901,0.55625,0.27473,0.18714,-0.07898,0.12783,0.02414]' AS vector(10)));
GO
SELECT q.Question, x.Product, x.Distance
FROM dbo.QuestionVectors AS q
CROSS APPLY (SELECT TOP 2 p.Product, VECTOR_DISTANCE('cosine', q.Embedding, p.Embedding) AS Distance
             FROM dbo.ProductVectors AS p ORDER BY Distance) AS x
ORDER BY q.QuestionID, x.Distance;
