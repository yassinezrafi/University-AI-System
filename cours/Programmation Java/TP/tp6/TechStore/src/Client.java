import java.io.FileWriter;
import java.io.IOException;
import java.util.ArrayList;

public class Client extends Personne {
    private static int idFacture = 0;
    private ArrayList<Element> panier;

    public Client(String nom, String prenom, ArrayList<Element> panier) {
        super(nom, prenom);
        this.panier = panier;
    }

    public Client(String nom, String prenom) {
        super(nom, prenom);
        this.panier = new ArrayList<Element>();
    }

    public ArrayList<Element> getPanier() {
        return panier;
    }

    public void setPanier(ArrayList<Element> panier) {
        this.panier = panier;
    }

    public Element trouverArticle(String reference) {
        for (int i = 0; i < panier.size(); i++) {
            Element e = panier.get(i);
            if (e.getReferenceArticle().equals(reference)) {
                return e;
            }
        }
        return null;
    }

    public void ajouterAuPanier(Stock stock, String reference, int quantite) {
        Element enStock = stock.trouverArticle(reference);
        if (enStock != null) {
            Element dansPanier = trouverArticle(reference);
            if (dansPanier != null) {
                dansPanier.setQuantite(dansPanier.getQuantite() + quantite);
            } else {
                panier.add(new Element(enStock.getArticle(), quantite));
            }
        }
    }

    public void mettreAjourQuantite(String reference, int nouvelleQuantite) {
        Element e = trouverArticle(reference);
        if (e != null) {
            e.setQuantite(nouvelleQuantite);
        }
    }

    public void supprimerArticle(String reference) {
        Element e = trouverArticle(reference);
        if (e != null) {
            panier.remove(e);
        }
    }

    public void annulerCommande() {
        panier.clear();
    }

    @Override
    public String toString() {
        String s = "Client : " + super.toString() + "\n";
        for (int i = 0; i < panier.size(); i++) {
            s += panier.get(i).toString() + "\n";
        }
        return s;
    }

    public void afficherMonPanier() {
        System.out.println(toString());
    }

    public void afficherStockCroissant(Stock stock) {
        stock.afficherCroissant();
    }

    public void afficherStockDecroissant(Stock stock) {
        stock.afficherDecroissant();
    }

    public double genererFacture() {
        double total = 0;
        String facture = "Article \t Quantite \t Prix unitaire \n";
        String path = "factures/";
        String file = path + "Facture_" + idFacture + ".txt";

        for (int i = 0; i < panier.size(); i++) {
            Element e = panier.get(i);
            total += e.getPrixArticle() * e.getQuantite();
            facture += e.getReferenceArticle()
                    + " \t\t\t " + e.getQuantite()
                    + "\t\t\t" + e.getPrixArticle() + " \n";
        }

        facture += "\n------------------------------\n"
                + "\t\t Total:\t" + total;

        try {
            FileWriter fw = new FileWriter(file);
            fw.write(facture + "\n\n");
            fw.close();
        } catch (IOException e) {
            e.printStackTrace();
        }

        idFacture++;
        return total;
    }

    public void finaliserCommande(Stock stock) {
        double total = genererFacture();
        System.out.println("Total de l'achat : " + total);
        for (int i = 0; i < panier.size(); i++) {
            Element e = panier.get(i);
            stock.retirerArticle(e.getReferenceArticle(), e.getQuantite());
        }
        panier.clear();
    }
}
