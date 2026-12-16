public class Smartphone extends Article {
    private String systeme;
    private double tailleEcran;

    public Smartphone(String reference, String nom, double prix, String systeme, double tailleEcran) {
        super(reference, nom, prix);
        this.systeme = systeme;
        this.tailleEcran = tailleEcran;
    }

    @Override
    public String toString() {
        return "[Smartphone] " + super.toString() + " | OS : " + systeme + " | Écran : " + tailleEcran + "\"";
    }
}
