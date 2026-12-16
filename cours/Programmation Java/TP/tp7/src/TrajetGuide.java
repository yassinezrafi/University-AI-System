public class TrajetGuide extends Trajet {
    private String nomGuide;

    public TrajetGuide(String destination, double distance, String nomGuide) {
        super(destination, distance);
        this.nomGuide = nomGuide;
    }

    public String toString() {
        return super.toString() + " - Guide : " + nomGuide;
    }
}
