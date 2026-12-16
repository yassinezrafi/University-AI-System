import java.util.Scanner;

public class Main {
    public static void main(String[] args) {
        Stock stock = new Stock();
        Administrateur gerant = new Administrateur("Ben Salah", "Marwa", stock);
        Client client = new Client("Trabelsi", "Yassine");

        gerant.ajouterArticle("PC-01", "Dell XPS 13", 3200.0, "Intel i7", 16, 5);
        gerant.ajouterArticle("SM-01", "Samsung Galaxy S24", 2450.5, "Android", 6.2, 8);
        gerant.ajouterArticle("AC-01", "Souris Logitech", 85.0, "USB / Bluetooth", 15);

        Scanner sc = new Scanner(System.in);
        int role;

        do {
            System.out.println("0 : Gérant, 1 : Client, 2 : Quitter");
            role = sc.nextInt();

            if (role == 0) {
                int choix;
                do {
                    System.out.println("\n0 : Ajouter un article");
                    System.out.println("1 : Modifier un article");
                    System.out.println("2 : Supprimer un article");
                    System.out.println("3 : Afficher le stock");
                    System.out.println("4 : Quitter");
                    choix = sc.nextInt();
                    sc.nextLine();

                    if (choix == 0) {
                        System.out.println("1 : Ordinateur, 2 : Smartphone, 3 : Accessoire");
                        int cat = sc.nextInt();
                        sc.nextLine();
                        System.out.print("Référence : ");
                        String ref = sc.nextLine();
                        System.out.print("Nom : ");
                        String nom = sc.nextLine();
                        System.out.print("Prix : ");
                        double prix = sc.nextDouble();
                        System.out.print("Quantité : ");
                        int qte = sc.nextInt();
                        sc.nextLine();

                        if (cat == 1) {
                            System.out.print("Processeur : ");
                            String cpu = sc.nextLine();
                            System.out.print("RAM : ");
                            int ram = sc.nextInt();
                            gerant.ajouterArticle(ref, nom, prix, cpu, ram, qte);
                        } else if (cat == 2) {
                            System.out.print("Système : ");
                            String os = sc.nextLine();
                            System.out.print("Taille écran : ");
                            double ecran = sc.nextDouble();
                            gerant.ajouterArticle(ref, nom, prix, os, ecran, qte);
                        } else if (cat == 3) {
                            System.out.print("Compatibilité : ");
                            String comp = sc.nextLine();
                            gerant.ajouterArticle(ref, nom, prix, comp, qte);
                        }
                    } else if (choix == 1) {
                        System.out.print("Référence : ");
                        String ref = sc.nextLine();
                        System.out.print("Nouveau nom : ");
                        String nom = sc.nextLine();
                        System.out.print("Nouveau prix : ");
                        double prix = sc.nextDouble();
                        System.out.print("Nouvelle quantité : ");
                        int qte = sc.nextInt();
                        gerant.modifierArticle(ref, nom, prix, qte);
                    } else if (choix == 2) {
                        System.out.print("Référence : ");
                        String ref = sc.nextLine();
                        gerant.supprimerArticle(ref);
                    } else if (choix == 3) {
                        gerant.afficherStock();
                    }
                } while (choix != 4);

            } else if (role == 1) {
                System.out.println("Bonjour cher/chère client(e)");
                int choix;
                do {
                    System.out.println("\n0 : Ajouter un article au panier");
                    System.out.println("1 : Consulter mon panier");
                    System.out.println("2 : Consulter les articles en stock");
                    System.out.println("3 : Mettre à jour la quantité d'un article dans le panier");
                    System.out.println("4 : Supprimer un article du panier");
                    System.out.println("5 : Finaliser la commande");
                    System.out.println("6 : Annuler la commande");
                    System.out.println("7 : Quitter");
                    choix = sc.nextInt();
                    sc.nextLine();

                    if (choix == 0) {
                        System.out.print("Référence : ");
                        String ref = sc.nextLine();
                        System.out.print("Quantité : ");
                        int qte = sc.nextInt();
                        client.ajouterAuPanier(stock, ref, qte);
                    } else if (choix == 1) {
                        client.afficherMonPanier();
                    } else if (choix == 2) {
                        System.out.println("0 : Prix croissant, 1 : Prix décroissant");
                        int tri = sc.nextInt();
                        if (tri == 0) {
                            client.afficherStockCroissant(stock);
                        } else {
                            client.afficherStockDecroissant(stock);
                        }
                    } else if (choix == 3) {
                        System.out.print("Référence : ");
                        String ref = sc.nextLine();
                        System.out.print("Nouvelle quantité : ");
                        int qte = sc.nextInt();
                        client.mettreAjourQuantite(ref, qte);
                    } else if (choix == 4) {
                        System.out.print("Référence : ");
                        String ref = sc.nextLine();
                        client.supprimerArticle(ref);
                    } else if (choix == 5) {
                        client.finaliserCommande(stock);
                    } else if (choix == 6) {
                        client.annulerCommande();
                    }
                } while (choix != 7);
            }
        } while (role != 2);

        sc.close();
    }
}
