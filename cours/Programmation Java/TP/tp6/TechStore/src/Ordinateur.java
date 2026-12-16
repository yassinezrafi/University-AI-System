public class Ordinateur extends Article {
    private String processeur;
    private int ram;

    public Ordinateur(String reference, String nom, double prix, String processeur, int ram) {
        super(reference, nom, prix);
        this.processeur = processeur;
        this.ram = ram;
    }

    @Override
    public String toString() {
        return "[Ordinateur] " + super.toString() + " | CPU : " + processeur + " | RAM : " + ram + " Go";
    }
}
