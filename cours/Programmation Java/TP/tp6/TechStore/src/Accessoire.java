public class Accessoire extends Article {
    private String compatibilite;

    public Accessoire(String reference, String nom, double prix, String compatibilite) {
        super(reference, nom, prix);
        this.compatibilite = compatibilite;
    }

    @Override
    public String toString() {
        return "[Accessoire] " + super.toString() + " | Compatibilité : " + compatibilite;
    }
}
