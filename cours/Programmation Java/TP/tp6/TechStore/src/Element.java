public class Element {
    private Article article;
    private int quantite;

    public Element(Article article, int quantite) {
        this.article = article;
        this.quantite = quantite;
    }

    public Article getArticle() {
        return article;
    }

    public void setArticle(Article article) {
        this.article = article;
    }

    public int getQuantite() {
        return quantite;
    }

    public void setQuantite(int quantite) {
        this.quantite = quantite;
    }

    public double getPrixArticle() {
        return article.getPrix();
    }

    public String getReferenceArticle() {
        return article.getReference();
    }

    @Override
    public String toString() {
        return article.toString() + " | Quantité : " + quantite;
    }
}
