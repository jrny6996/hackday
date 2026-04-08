/** Must match backend `models.LOCATION_EMBEDDING_DIM`. */
export const LOCATION_EMBEDDING_DIM = 4

export type LocationRecord = {
  id: number
  name: string
  embedding: number[]
}
