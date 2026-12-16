public abstract class Article {
    protected String reference;
    protected String nom;
    protected double prix;

    public Article(String reference, String nom, double prix) {
        this.reference = reference;
        this.nom = nom;
        this.prix = prix;
    }
    public String getReference() {
        return reference;
    }
    public void setReference(String reference) {
        this.reference = reference;
    }
    public String getNom() {
        return nom;
    }
    public void setNom(String nom) {
        this.nom = nom;
    }
    public double getPrix() {
        return prix;
    }
   public void setPrix(double prix) {
        this.prix = prix;
    }
    @Override
    public String toString() {
        return "Réf : " + reference + " | Nom : " + nom + " | Prix : " + prix + " DT";
    }
}
