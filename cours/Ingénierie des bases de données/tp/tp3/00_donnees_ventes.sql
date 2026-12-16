INSERT INTO CLIENT (codc, nom, ca) VALUES (1, 'Ben Salah Amine', 6900);
INSERT INTO CLIENT (codc, nom, ca) VALUES (2, 'Trabelsi Mariem', 5000);
INSERT INTO CLIENT (codc, nom, ca) VALUES (3, 'Gharbi Yasmine', 1480);
INSERT INTO CLIENT (codc, nom, ca) VALUES (4, 'Mansouri Hedi', 1000);
INSERT INTO CLIENT (codc, nom, ca) VALUES (5, 'Ayari Amina', 450);
INSERT INTO CLIENT (codc, nom, ca) VALUES (6, 'Baccouche Sami', 0);
INSERT INTO CLIENT (codc, nom, ca) VALUES (7, 'Saidi Rania', 2400);
INSERT INTO CLIENT (codc, nom, ca) VALUES (8, 'Ben Salem Hatem', 9000);

INSERT INTO PRODUIT (codp, lib, pu, qtes, seuil) VALUES (101, 'Souris filaire', 25, 8, 10);
INSERT INTO PRODUIT (codp, lib, pu, qtes, seuil) VALUES (102, 'Clavier', 75, 15, 10);
INSERT INTO PRODUIT (codp, lib, pu, qtes, seuil) VALUES (103, 'Cle USB 32 Go', 40, 5, 8);
INSERT INTO PRODUIT (codp, lib, pu, qtes, seuil) VALUES (104, 'Disque dur externe', 180, 4, 5);
INSERT INTO PRODUIT (codp, lib, pu, qtes, seuil) VALUES (105, 'Ecran 24 pouces', 450, 10, 10);
INSERT INTO PRODUIT (codp, lib, pu, qtes, seuil) VALUES (106, 'Ordinateur portable', 2200, 6, 3);
INSERT INTO PRODUIT (codp, lib, pu, qtes, seuil) VALUES (107, 'Casque audio', 90, 0, 5);
INSERT INTO PRODUIT (codp, lib, pu, qtes, seuil) VALUES (108, 'Webcam', 100, 12, 4);
INSERT INTO PRODUIT (codp, lib, pu, qtes, seuil) VALUES (109, 'Imprimante', 600, 2, 4);
INSERT INTO PRODUIT (codp, lib, pu, qtes, seuil) VALUES (110, 'Cable HDMI', 15, 30, 10);
INSERT INTO PRODUIT (codp, lib, pu, qtes, seuil) VALUES (111, 'SSD 512 Go', 280, 7, 7);
INSERT INTO PRODUIT (codp, lib, pu, qtes, seuil) VALUES (112, 'Sac ordinateur', 65, 3, 5);

INSERT INTO COMMANDE (numc, codc, datc) VALUES (1001, 1, DATE '2026-01-05');
INSERT INTO COMMANDE (numc, codc, datc) VALUES (1002, 1, DATE '2026-01-20');
INSERT INTO COMMANDE (numc, codc, datc) VALUES (1003, 2, DATE '2026-02-10');
INSERT INTO COMMANDE (numc, codc, datc) VALUES (1004, 3, DATE '2026-02-14');
INSERT INTO COMMANDE (numc, codc, datc) VALUES (1005, 3, DATE '2026-02-20');
INSERT INTO COMMANDE (numc, codc, datc) VALUES (1006, 4, DATE '2026-03-02');
INSERT INTO COMMANDE (numc, codc, datc) VALUES (1007, 5, DATE '2026-03-05');
INSERT INTO COMMANDE (numc, codc, datc) VALUES (1008, 6, DATE '2026-03-06');
INSERT INTO COMMANDE (numc, codc, datc) VALUES (1009, 7, DATE '2026-03-10');
INSERT INTO COMMANDE (numc, codc, datc) VALUES (1010, 8, DATE '2026-03-15');

INSERT INTO PC (numc, codp, qtec) VALUES (1001, 106, 2);
INSERT INTO PC (numc, codp, qtec) VALUES (1001, 105, 2);
INSERT INTO PC (numc, codp, qtec) VALUES (1001, 101, 4);
INSERT INTO PC (numc, codp, qtec) VALUES (1002, 109, 2);
INSERT INTO PC (numc, codp, qtec) VALUES (1002, 102, 4);
INSERT INTO PC (numc, codp, qtec) VALUES (1003, 106, 2);
INSERT INTO PC (numc, codp, qtec) VALUES (1003, 109, 1);
INSERT INTO PC (numc, codp, qtec) VALUES (1004, 105, 2);
INSERT INTO PC (numc, codp, qtec) VALUES (1004, 108, 1);
INSERT INTO PC (numc, codp, qtec) VALUES (1004, 110, 2);
INSERT INTO PC (numc, codp, qtec) VALUES (1005, 105, 1);
INSERT INTO PC (numc, codp, qtec) VALUES (1006, 105, 2);
INSERT INTO PC (numc, codp, qtec) VALUES (1006, 108, 1);
INSERT INTO PC (numc, codp, qtec) VALUES (1007, 105, 1);
INSERT INTO PC (numc, codp, qtec) VALUES (1009, 106, 1);
INSERT INTO PC (numc, codp, qtec) VALUES (1009, 103, 5);
INSERT INTO PC (numc, codp, qtec) VALUES (1010, 106, 4);
INSERT INTO PC (numc, codp, qtec) VALUES (1010, 108, 2);

INSERT INTO FACTURE (numf, codc, montf, datf) VALUES (5001, 1, 5400, DATE '2026-01-07');
INSERT INTO FACTURE (numf, codc, montf, datf) VALUES (5002, 1, 1500, DATE '2026-01-22');
INSERT INTO FACTURE (numf, codc, montf, datf) VALUES (5003, 2, 5000, DATE '2026-02-12');
INSERT INTO FACTURE (numf, codc, montf, datf) VALUES (5004, 3, 1030, DATE '2026-02-16');
INSERT INTO FACTURE (numf, codc, montf, datf) VALUES (5005, 3, 450, DATE '2026-02-22');
INSERT INTO FACTURE (numf, codc, montf, datf) VALUES (5006, 4, 1000, DATE '2026-03-04');
INSERT INTO FACTURE (numf, codc, montf, datf) VALUES (5007, 5, 450, DATE '2026-03-07');
INSERT INTO FACTURE (numf, codc, montf, datf) VALUES (5008, 7, 2400, DATE '2026-03-12');
INSERT INTO FACTURE (numf, codc, montf, datf) VALUES (5009, 8, 9000, DATE '2026-03-17');

COMMIT;

SELECT 'CLIENT' AS nom_table, COUNT(*) AS nb_lignes FROM CLIENT
UNION ALL SELECT 'PRODUIT', COUNT(*) FROM PRODUIT
UNION ALL SELECT 'COMMANDE', COUNT(*) FROM COMMANDE
UNION ALL SELECT 'PC', COUNT(*) FROM PC
UNION ALL SELECT 'FACTURE', COUNT(*) FROM FACTURE
ORDER BY nom_table;
