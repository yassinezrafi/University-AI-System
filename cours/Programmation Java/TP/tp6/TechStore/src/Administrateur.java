public class Administrateur extends Personne {
    private Stock stock;

    public Administrateur(String nom, String prenom) {
        super(nom, prenom);
        this.stock = new Stock();
    }

    public Administrateur(String nom, String prenom, Stock stock) {
        super(nom, prenom);
        this.stock = stock;
    }

    public Stock getStock() {
        return stock;
    }

    public void setStock(Stock stock) {
        this.stock = stock;
    }

    public void ajouterArticle(String reference, String nom, double prix, String processeur, int ram, int quantite) {
        stock.ajouterArticle(new Ordinateur(reference, nom, prix, processeur, ram), quantite);
    }

    public void ajouterArticle(String reference, String nom, double prix, String systeme, double tailleEcran, int quantite) {
        stock.ajouterArticle(new Smartphone(reference, nom, prix, systeme, tailleEcran), quantite);
    }

    public void ajouterArticle(String reference, String nom, double prix, String compatibilite, int quantite) {
        stock.ajouterArticle(new Accessoire(reference, nom, prix, compatibilite), quantite);
    }

    public void modifierArticle(String reference, String nom, double prix, int quantite) {
        stock.modifierArticle(reference, nom, prix, quantite);
    }

    public void supprimerArticle(String reference) {
        stock.supprimerArticle(reference);
    }

    public void afficherStock() {
        System.out.println(stock.toString());
    }

    @Override
    public String toString() {
        return "Administrateur : " + super.toString() + "\n" + stock.toString();
    }
}
